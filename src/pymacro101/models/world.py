"""Models with other countries: why they trade, and what a currency is worth."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GAP, GRAY, INK, QUIET, SHIFT, axis
from pymacro101._model import Model
from pymacro101._say import goes, minus, output, tenth
from pymacro101.models._make import fast
from pymacro101.models.countries import currency_world, trade_world
from pymacro101.models.island import bars
from pymacro101.models.shortrun import _own_graph, spending_curve


class Trade(Model):
    """Two countries and two goods. Each worker can make apples or computers."""

    keywords = ("p", "a", "c", "A", "C", "n", "m")
    positive = ("p", "a", "c", "A", "C")
    whole = ("n", "m")
    limits = {"n": (0, None, "It is a number of workers."), "m": (0, None, "It is a number of workers.")}
    example = "price here = a / c"
    meaning = {
        "p": "world price of a computer, in apples",
        "a": "apples that one worker of Islandia makes",
        "c": "computers that one worker of Islandia makes",
        "A": "apples that one worker of Mainland makes",
        "C": "computers that one worker of Mainland makes",
        "n": "workers of Islandia who go from computers to apples",
        "m": "workers of Mainland who go from apples to computers",
        "price here": "apples that Islandia gives up for one computer",
        "price there": "apples that Mainland gives up for one computer",
        "extra apples": "number of extra apples in the world",
        "extra computers": "number of extra computers in the world",
    }
    rows = [
        "price here = a / c",
        "price there = A / C",
        "extra apples = a n − A m",
        "extra computers = C m − c n",
    ]
    axes = (("a", "price here"), ("n", "extra apples"))
    reach = {"p": (1.0, 5.0), "a": (0.5, 10.0), "c": (0.5, 5.0), "A": (0.5, 10.0), "C": (0.5, 5.0)} | {
        "n": (0.0, 10.0),
        "m": (0.0, 10.0),
    }
    graphs = {"prices": "_draw_prices", "workers": "_draw_workers", "world": "_draw_world"}
    speak = "level"

    def _draw_world(self, country: str = "Japan") -> Graph:
        """Exports and imports of real countries."""
        return trade_world(country)

    other = "Mainland"

    def _draw_prices(self) -> Graph:
        """What one worker of each country can have, alone and with trade."""
        d = Drawing(self)
        d.shift = ["p", "a", "c", "A", "C"]
        here, there, p = d.now("price here"), d.now("price there"), d.now("p")
        low, high = calc("least", here, there), calc("most", here, there)
        deal = calc("least", calc("-", p, low), calc("-", high, p))  # positive when both countries win
        deal = calc("-", deal, 1e-6)
        wide = level(
            8,
            calc(
                "*",
                calc("most", if_positive(deal, calc("*", p, d.now("C")), 0), calc("most", d.now("a"), d.now("A"))),
                1.1,
            ),
        )
        tall = level(4, calc("*", calc("most", calc("/", d.now("a"), p), calc("most", d.now("c"), d.now("C"))), 1.1))
        for panel, apples, computers, name in (("", "a", "c", self.place), ("2", "A", "C", self.other)):
            own_a, own_c = d.now(apples), d.now(computers)
            best_a = if_positive(deal, calc("most", own_a, calc("*", p, own_c)), own_a)
            best_c = if_positive(deal, calc("most", own_c, calc("/", own_a, p)), own_c)
            alone, win = (
                [calc("*", own_a, 0.5), calc("*", own_c, 0.5)],
                [calc("*", best_a, 0.5), calc("*", best_c, 0.5)],
            )
            d.line([own_a, 0], [0, own_c], INK, f"{name} alone<br>apples: %{{x:.3~g}}<br>computers: %{{y:.3~g}}", panel)
            d.line([best_a, 0], [0, best_c], BLUE, f"{name} with trade<br>apples: %{{x:.3~g}}<br>computers: %{{y:.3~g}}", panel, visible=if_positive(deal, True, False))  # fmt: skip
            d.arrow([alone[0], win[0]], [alone[1], win[1]], SHIFT, 1, panel, short=0.35)
            d.dot(*alone, color=QUIET, hollow=True, panel=panel, hover=words("half of each good, alone<br>apples: ", alone[0], "<br>computers: ", alone[1]))  # fmt: skip
            d.dot(*win, color=INK, panel=panel, hover=words("half of each good, with trade<br>apples: ", win[0], "<br>computers: ", win[1]), visible=if_positive(deal, True, False))  # fmt: skip
            d.note(0, 1, f"<b>One worker of {name}</b>", INK, panel, xanchor="left", yanchor="bottom", yshift=4)
            d.layout["annotations"][-1]["y"] = tall
            d.note(own_a, 0, "alone", INK, panel, xanchor="right", yanchor="bottom", xshift=-10, yshift=4)
            if panel:
                d.note(best_a, 0, if_positive(deal, "with trade", ""), BLUE, panel, xanchor="right", yanchor="bottom", xshift=-10, yshift=18)  # fmt: skip
            else:
                d.note(0, best_c, if_positive(deal, "with trade", ""), BLUE, panel, xanchor="left", yanchor="bottom", xshift=10)  # fmt: skip
            d.layout["xaxis" + panel] = axis("Apples", range=[0, wide]) | ({"anchor": "y2"} if panel else {})
            d.layout["yaxis" + panel] = axis("Computers", range=[0, tall]) | ({"anchor": "x2"} if panel else {})
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20, "t": 30}
        makes = if_positive(
            calc("-", here, there),
            f"{self.place} makes apples, {self.other} makes computers",
            f"{self.place} makes computers, {self.other} makes apples",
        )
        n = d.start_numbers
        first = f"A worker of {self.other} makes more apples and more computers than a worker of {self.place}."
        first = when("any", "", first) if n["A"] > n["a"] and n["C"] > n["c"] else ""
        still = (
            "Can both still win from trade? Move the price p."
            if first
            else "Can both win from trade? Move the price p."
        )
        tell = [
            if_positive(
                deal,
                words(makes, ", and both have more than alone"),
                if_positive(
                    calc("-", calc("size", calc("-", here, there)), 1e-6),
                    if_positive(
                        calc("-", p, calc("-", high, 1e-6)),
                        "nobody wants to make apples, so the two countries do not trade",
                        "nobody wants to make computers, so the two countries do not trade",
                    ),
                    "a computer costs the same number of apples in both countries, so trade brings nothing",
                ),
            )
        ]
        story = d.story([], d.shift, still, [], first, tell)
        rule = f"alone, a computer costs {self.place} a / c apples, and {self.other} A / C apples"
        return d.finish(
            f"{self.place} and {self.other}: why trade?", story, d.sliders(d.shift), [*d.equation("price here"), *d.equation("price there")], rule
        )  # fmt: skip

    def _predicted(self, y, guess, first):
        bar = {"extra apples": "apples", "extra computers": "computers"}.get(y)
        return self._own(self._draw_workers(), first, bar, guess, y, guess) if bar else None

    def _draw_workers(self) -> Graph:
        """The same number of workers in other jobs: what does the world gain?"""
        self._need("workers", "extra apples", "extra computers")
        d = Drawing(self)
        d.shift = ["n", "m"]
        apples, computers = d.now("extra apples"), d.now("extra computers")
        d.data = []
        bars(d, ["apples", "computers"], [0, 0], [apples, computers], [BLUE, INK])
        size = level(4, calc("*", calc("most", calc("size", apples), calc("size", computers)), 1.2))
        d.layout["xaxis"] = axis("", showgrid=False, zeroline=False)
        d.layout["yaxis"] = axis("Extra goods in the world", range=[calc("*", size, -1), size], zerolinewidth=1.6)
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        both = calc("-", calc("least", apples, computers), 1e-6)
        good = calc("-", calc("most", apples, computers), 1e-6)
        notes = [
            {
                "moved": d.shift,
                "text": if_positive(
                    both,
                    "The world has more of both goods, and nobody works more.",
                    if_positive(good, "The world has more of one good and less of the other one.", ""),
                ),
            }
        ]
        tell = [words("the world has ", _more(apples, "apples")), _more(computers, "computers")]
        still = "Nobody works more. Can the world have more apples and also more computers? Move n and m."
        story = d.story([], d.shift, still, notes, tell=tell)
        return d.finish(
            "The same workers in other jobs", story, d.sliders(d.shift), [*d.equation("extra apples"), *d.equation("extra computers")]
        )  # fmt: skip


def _more(x: object, what: str) -> dict:
    """2 more apples, 1 more computer"""

    def said(size: object, word: str) -> dict:
        one = calc("-", 1e-6, calc("size", calc("-", size, 1)))
        return words(size, f" {word} ", if_positive(one, what[:-1], what))

    return if_positive(
        calc("-", x, 1e-6),
        said(x, "more"),
        if_positive(calc("-", minus(x), 1e-6), said(minus(x), "fewer"), f"the same number of {what}"),
    )


class Worker(Model):
    """One worker, who can make apples or computers. The price of a computer is what it costs in apples."""

    keywords = ("apples per worker", "computers per worker", "world price")
    positive = ("apples per worker", "computers per worker", "world price")
    only_positive = True
    example = "price of a computer = apples per worker / computers per worker"
    meaning = {
        "apples per worker": "in one day",
        "computers per worker": "in one day",
        "price of a computer": "number of apples that people give up for one computer",
        "world price": "apples for one computer in other countries",
    }
    rows = [example]
    axes = (("apples per worker", "price of a computer"),)
    reach = {"apples per worker": (0.5, 10.0), "computers per worker": (0.5, 5.0), "world price": (0.5, 8.0)}
    graphs = {"worker": "_draw_worker"}
    speak = "level"

    def _draw_worker(self) -> Graph:
        """What one worker can have: alone, and with trade."""
        self._need("worker", "price of a computer")
        a, c, world = "apples per worker", "computers per worker", "world price"
        for i in (a, c):
            if i not in self._numbers:
                raise ValueError(f"The graph needs the number {i} in your model.")
        d = Drawing(self)
        trades = world in self._numbers
        d.shift = [i for i in (world, a, c) if i in self._numbers]
        apples, computers, price = d.now(a), d.now(c), d.now("price of a computer")
        best_a, best_c = apples, computers
        if trades:  # a worker makes the good that is worth more abroad, and buys the other one
            p = d.now(world)
            best_a, best_c = (
                calc("most", apples, calc("*", computers, p)),
                calc("most", computers, calc("/", apples, p)),
            )
            d.line([best_a, 0], [0, best_c], BLUE, "with trade<br>apples: %{x:.3~g}<br>computers: %{y:.3~g}")
            d.note(0, best_c, "with trade", BLUE, xanchor="left", yanchor="bottom", xshift=10)
        old = [d.start(a), 0], [0, d.start(c)]
        d.line(*old, GRAY, dash="dash", width=2, visible=when([a, c], True, False))
        d.line([apples, 0], [0, computers], INK, "alone<br>apples: %{x:.3~g}<br>computers: %{y:.3~g}")
        d.note(apples, 0, "alone", INK, xanchor="right", yanchor="bottom", xshift=-10, yshift=4)
        d.dot(apples, 0, color=INK, hover=words("only apples: ", apples))
        d.dot(0, computers, color=INK, hover=words("only computers: ", computers))
        d.layout["xaxis"] = axis("Apples", range=[0, level(5, calc("*", best_a, 1.1))])
        d.layout["yaxis"] = axis("Computers", range=[0, level(2, calc("*", best_c, 1.15))])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        one = words("One more computer costs ", price, " apples, because the same work makes ", apples, " apples or ", computers, if_positive(calc("size", calc("-", computers, 1)), " computers.", " computer."))  # fmt: skip
        still = "Which number would make a computer cheaper here? Move a slider."
        tell = [goes(d, "the price of a computer", price, d.start("price of a computer"), " apples")]
        notes = []
        if trades:
            gap = calc("-", calc("size", calc("-", p, price)), 1e-6)
            deal = if_positive(calc("-", p, price), "A computer is worth more abroad, so this worker makes computers and buys apples.", "A computer is cheaper abroad, so this worker makes apples and buys computers.")  # fmt: skip
            notes = [
                {"moved": d.shift, "text": if_positive(gap, deal, "Both prices are the same, so trade brings nothing.")}
            ]
            still = "Can this worker have more with trade? Move the world price."
        story = d.story([], d.shift, still, notes, one, tell)
        return d.finish(
            words("What can one worker of ", d.place(), " have?"), story, d.sliders(d.shift), d.equation("price of a computer"), "the price is what people give up"
        )  # fmt: skip


def worker(**numbers: float) -> Worker:
    """The library's own version of the model of one worker, to check the equations of a student."""
    name = numbers.pop("name")
    return fast(Worker, name, {"apples per worker": 4, "computers per worker": 1} | numbers)


def trade(
    p: float = 3,
    a: float = 4,
    c: float = 1,
    A: float = 6,
    C: float = 3,
    n: int = 0,
    m: int = 0,
    name: str = "Islandia",
) -> Trade:
    """Why countries trade: pm.trade().plot()

    pm.trade().plot("workers")    the same workers in other jobs

    p: the world price of a computer, in apples
    a, c: the apples or the computers that one worker of Islandia makes
    A, C: the apples or the computers that one worker of Mainland makes
    n, m: workers who change their job, for the graph "workers"
    """
    return fast(Trade, name, {"p": p, "a": a, "c": c, "A": A, "C": C, "n": n, "m": m})


class Currency(Model):
    """The interest rate, the currency, and the border: a country can choose only two of three things."""

    keywords = ("foreign i", "own i", "fixed", "free", "a", "π", "b", "r", "c", "P", "foreign P")
    arguments = {"foreign i": "foreign", "own i": "own", "π": "inflation", "foreign P": "foreign_prices", "P": "prices"}
    positive = ("P", "foreign P")
    switches = {
        "fixed": ("a flexible currency", "a fixed currency"),
        "free": ("limits on money at the border", "an open border for money"),
    }
    limits = {"own i": (0, None, "People would keep cash, because cash pays 0.")} | {
        "foreign i": (0, None, "People would keep cash, because cash pays 0.")
    }
    example = "R = i − π"
    meaning = {
        "foreign i": "interest rate abroad",
        "own i": "interest rate that Islandia wants",
        "fixed": "the currency is fixed",
        "free": "money can cross the border freely",
        "a": "demand shock",
        "π": "inflation",
        "b": "interest sensitivity, with trade",
        "r": "normal real interest rate",
        "c": "how strongly the currency answers to the interest rate",
        "P": "price level of the island",
        "foreign P": "price level abroad",
        "normal E": "normal value of the currency",
        "i": "interest rate of Islandia",
        "E": "value of the currency",
        "R": "real interest rate",
        "x": "output gap",
    }
    rows = [
        "normal E = foreign P / P",
        "i = own i + fixed × free × (foreign i − own i)",
        "E = normal E × (1 + (1 − fixed) × free × c × (i − foreign i) / 100)",
        "R = i − π",
        "x = a − b (R − r)",
    ]
    axes = (("foreign i", "x"), ("P", "normal E"))
    reach = {"foreign i": (0.0, 8.0), "own i": (0.0, 8.0), "a": (-6.0, 6.0), "b": (0.0, 6.0), "P": 3, "foreign P": 3}
    graphs = {"rates": "_draw_rates", "prices": "_draw_prices", "world": "_draw_world"}
    speak = "level"

    def _draw_world(self, country: str = "Japan") -> Graph:
        """Inflation and the price of a dollar in real countries."""
        return currency_world(country)

    def _draw_rates(self) -> Graph:
        """Spending on the island, and the interest rate and the currency compared with other countries."""
        d = Drawing(self)
        both = spending_curve(d, "R")
        both.draw()
        d.line([-60, 60], [d.start("R")] * 2, GRAY, dash="dash", width=2, visible=when(both.along, True, False))
        d.line([-60, 60], [d.now("R")] * 2, INK, words("the real interest rate: ", d.now("R")), width=2.2)
        both.dot_now()
        rate, coin = d.now("i − foreign i"), d.now("100 × (E / normal E − 1)")
        bars(
            d,
            ["interest rate,<br>own − abroad", "currency,<br>now − normal"],
            [0, 0],
            [rate, coin],
            [INK, GAP],
            panel="2",
        )
        size = level(8, calc("*", calc("most", calc("size", rate), calc("size", coin)), 1.2))
        d.layout["xaxis2"] = axis("", showgrid=False, zeroline=False, anchor="y2")
        d.layout["yaxis2"] = axis("Difference (percent)", range=[calc("*", size, -1), size], anchor="x2", zerolinewidth=1.6)  # fmt: skip
        d.two_panels()
        fixed, free, letters = d.now("fixed"), d.now("free"), ["foreign i", "own i", "fixed", "free", "a"]
        gone = calc(
            "-", 0.0005, calc("size", d.now("i − own i"))
        )  # positive when the island has the rate that it wants
        notes = [
            {
                "moved": ["foreign i", "own i", "fixed", "free"],
                "text": if_positive(
                    free,
                    if_positive(
                        fixed,
                        if_positive(gone, "", "The currency is fixed and the border is open, so Islandia has to take the interest rate from abroad."),
                        "The value of the currency can change, so Islandia can choose its own interest rate.",
                    ),
                    if_positive(
                        fixed,
                        "Islandia keeps its currency and its interest rate, but people cannot move their money freely.",
                        "",
                    ),
                ),
            }
        ]  # fmt: skip
        tell = [
            goes(d, "the interest rate of Islandia", d.now("i"), d.start("i"), " percent"),
            if_positive(
                calc("-", minus(coin), 0.05),
                words("its currency loses ", tenth(minus(coin)), " percent of its value"),
                if_positive(calc("-", coin, 0.05), words("its currency gains ", tenth(coin), " percent"), "its currency keeps its value"),
            ),
            output(d, d.now("x")),
        ]  # fmt: skip
        still = "Interest rates abroad rise: move foreign i to 5. What must Islandia do? Then let the currency move, and look again."
        story = d.story([], both.letters + ["fixed", "free"], still, notes, tell=tell)
        story["inputs"] = [i for n, i in enumerate(story["inputs"]) if i not in story["inputs"][:n]]
        return d.finish(
            words("The currency of ", d.place(), " and interest rates abroad"),
            story,
            d.sliders(letters),
            [*d.equation("R"), *d.equation("x")],
            "R = i − π &nbsp; and &nbsp; x = a − b (R − r)",
        )

    def _predicted(self, y, guess, first):
        return _own_graph(self, self._draw_rates(), y, guess, first)

    def _draw_prices(self) -> Graph:
        """The value of the currency for every price level of the island."""
        graph = Drawing(self).curve("P", "normal E")
        graph._picture.title = words("Prices and the currency of ", Drawing(self).place())
        graph._picture.story["still"] = (
            "All prices on the island double: move P. How much of its value does the currency lose? Then move the prices abroad."
        )
        return graph


def currency(
    foreign: float = 4,
    own: float = 4,
    fixed: bool = True,
    free: bool = True,
    a: float = 0,
    inflation: float = 2,
    b: float = 3,
    r: float = 2,
    c: float = 5,
    prices: float = 2,
    foreign_prices: float = 200,
    name: str = "Islandia",
) -> Currency:
    """Interest rates and the currency: pm.currency().plot()

    pm.currency().change(foreign=5).plot()                 rates abroad rise
    pm.currency(fixed=False).change(foreign=5).plot()      the same with a flexible currency
    pm.currency().plot("prices")                           what is a currency worth?

    foreign, own: the interest rate abroad, and the one that the island wants
    fixed: True when the currency keeps its value
    free: True when money can cross the border
    a: a shock to demand
    inflation, b, r: inflation, the interest sensitivity, and the normal real interest rate
    c: how much the currency changes, in percent, when the two interest rates differ by 1
    prices, foreign_prices: the price of the same goods on the island and abroad
    """
    numbers = {"foreign i": foreign, "own i": own, "fixed": fixed, "free": free, "a": a, "π": inflation}
    numbers |= {"b": b, "r": r, "c": c, "P": prices, "foreign P": foreign_prices}
    return fast(Currency, name, numbers)
