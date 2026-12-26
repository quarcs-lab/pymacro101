"""What a currency is worth, and what a fixed one costs."""

from __future__ import annotations

from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import GAP, GRAY, INK, axis
from pymacro101._model import Model
from pymacro101._say import goes, minus, output, tenth
from pymacro101.models._make import fast
from pymacro101.models.countries import currency_world
from pymacro101.models.island import bars
from pymacro101.models.shortrun import _own_graph, spending_curve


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
