"""What a currency is worth, and what a fixed one costs.

E counts the notes of the other country for one coin, so a higher E is always a stronger coin.
"""

from __future__ import annotations

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing
from pymacro101._live import Graph, calc, if_positive, level, when, words
from pymacro101._look import GAP, GRAY, INK, axis
from pymacro101._model import Model
from pymacro101._say import goes, minus, output, tenth
from pymacro101.models._make import fast
from pymacro101.models.coins import (
    box_graph,
    choice_graph,
    debt_graph,
    goals_graph,
    haircut_graph,
    jump_graph,
    ways_graph,
)
from pymacro101.models.countries import currency_world
from pymacro101.models.island import bars
from pymacro101.models.realcoins import RealCurrency, real_currency
from pymacro101.models.shortrun import _own_graph, shocks, spending_curve

CASH = "People would keep cash, because cash pays 0."
YEARS = 3  # how long the rate abroad stays high in the graph "bill"


class Currency(Model):
    """The interest rate, the currency, and the border: a country can choose only two of three things."""

    keywords = ("foreign i", "own i", "fixed", "free", "a", "π", "foreign π", "loans", "trade", "r", "c", "P", "foreign P")  # fmt: skip
    arguments = {"foreign i": "foreign", "own i": "own", "π": "inflation", "foreign π": "foreign_inflation", "foreign P": "foreign_prices", "P": "prices"}  # fmt: skip
    positive = ("P", "foreign P")
    switches = {
        "fixed": ("a flexible coin", "a fixed coin"),
        "free": ("limits on money at the border", "an open border for money"),
    }
    limits = {"own i": (0, None, CASH), "foreign i": (0, None, CASH)} | {
        i: (0, None, "It says how strongly spending answers to the interest rate.") for i in ("loans", "trade")
    }
    example = "x = a − loans (R − r) − trade (R − foreign R)"
    meaning = {
        "foreign i": "interest rate abroad",
        "own i": "interest rate that Islandia wants",
        "fixed": "the value of the coin is fixed",
        "free": "money can cross the border freely",
        "a": "demand shock",
        "π": "inflation",
        "foreign π": "inflation abroad",
        "loans": "how strongly loans answer to the interest rate",
        "trade": "how strongly trade answers to it, when the coin can move",
        "r": "normal real interest rate",
        "c": "how many percent the coin moves for one point of interest",
        "P": "price of a basket on the island, in coins",
        "foreign P": "price of the same basket abroad, in notes",
        "normal E": "value of a coin in notes",
        "foreign R": "real interest rate abroad",
        "move": "the coin can move (1 for yes)",
        "i": "interest rate of Islandia",
        "R": "real interest rate",
        "E": "value of a coin in notes",
        "x": "output gap",
    }
    rows = [
        "normal E = foreign P / P",
        "foreign R = foreign i − foreign π",
        "move = (1 − fixed) × free",
        "i = own i + fixed × free × (foreign i − own i)",
        "R = i − π",
        "E = normal E × (1 + move × c × (R − foreign R) / 100)",
        "x = a − loans (R − r) − move × trade (R − foreign R)",
    ]
    axes = (("foreign i", "x"), ("P", "normal E"))
    reach = {"foreign i": (0.0, 8.0), "own i": (0.0, 8.0), "a": (-6.0, 6.0), "loans": (0.0, 5.0), "trade": (0.0, 5.0), "P": 3, "foreign P": 3}  # fmt: skip
    graphs = {
        "rates": "_draw_rates",
        "prices": "_draw_prices",
        "haircut": "_draw_haircut",
        "jump": "_draw_jump",
        "ways": "_draw_ways",
        "choice": "_draw_choice",
        "bill": "_draw_bill",
        "goals": "_draw_goals",
        "box": "_draw_box",
        "debt": "_draw_debt",
        "world": "_draw_world",
    }
    speak = "level"

    def _all(self, graph: str) -> dict[str, float]:
        """The numbers for a graph that asks another question about the same island."""
        self._need(graph, *self.keywords)
        return {i: self[i] for i in (*self.keywords, "R", "foreign R")}

    def _draw_haircut(self) -> Graph:
        """Fish can travel and a haircut cannot, so life is cheap where a worker makes little."""
        return haircut_graph(self.place)

    def _draw_jump(self) -> Graph:
        """The value of a coin over the years, when two interest rates differ for some of them."""
        now = self._all("jump")
        return jump_graph(self.place, now)

    def _draw_ways(self) -> Graph:
        """One point of interest with a coin that stands still, and with a coin that moves."""
        return ways_graph(self.place, self._all("ways"))

    def _draw_choice(self) -> Graph:
        """The same news on an island with a flexible coin, and on one with a fixed coin."""
        return choice_graph(self.place, self._all("choice"))

    def _draw_goals(self) -> Graph:
        """A triangle with three goals, and the two that the island has chosen."""
        self._need("goals", *self.keywords)
        return goals_graph(self)

    def _draw_box(self) -> Graph:
        """The notes that a bank keeps for its promise, when prices rise too fast."""
        return box_graph(self.place)

    def _draw_debt(self) -> Graph:
        """A public debt in the money of others, before and after the coin falls."""
        return debt_graph(self.place)

    def _draw_bill(self) -> Graph:
        """A flexible coin, a high interest rate abroad for some years, and the time after it."""
        now = self._all("bill")
        gain = now["trade"] * (now["foreign R"] - now["r"]) or now["trade"]
        graph = shocks(a=gain, b=now["loans"] + now["trade"], years=YEARS, name=self.place).plot()
        d = Drawing(self)
        graph._picture.title = words("High interest rates abroad, and the years after them in ", d.place())
        story = graph._picture.story
        ask = "What happens when the rate abroad falls back? Press Play."
        story["first"] = words(ask, " ", story["first"]) if story.get("first") else ask
        graph._picture.source = "The coin is flexible here. A real rate abroad that is 1 point higher brings a = trade × 1. In truth, the coin climbs back slowly, so the help becomes smaller from year to year."  # fmt: skip
        return graph

    def _draw_world(self, country: str = "Japan") -> Graph:
        """Inflation and the price of a dollar in real countries."""
        return currency_world(country)

    def _draw_rates(self) -> Graph:
        """Spending on the island, and the interest rate and the coin compared with other countries."""
        if not {"R", "x"} <= set(self._values):  # a typed model about prices has a graph of its own
            raise eq.EquationError("The graph 'rates' needs the letters R and x.")
        self._need("rates", "foreign R", "E")
        d = Drawing(self)
        both = spending_curve(d, "R")
        # a rate abroad can move the point and the line at once, so an arrow for each step
        d.shift = both.along = [*dict.fromkeys([*both.letters, *both.along, "equation"])]
        both.draw()
        d.line([-60, 60], [d.start("R")] * 2, GRAY, dash="dash", width=2, visible=when(both.along, True, False))
        d.line([-60, 60], [d.now("R")] * 2, INK, words("the real interest rate: ", d.now("R")), width=2.2)
        both.dot_now()
        usual = d.now("normal E") if "normal E" in d.names else d.start("E")
        rate, coin = d.now("R − foreign R"), calc("*", calc("-", calc("/", d.now("E"), usual), 1), 100)
        bars(d, ["interest rate,<br>own − abroad", "the coin,<br>now − normal"], [0, 0], [rate, coin], [INK, GAP], panel="2")  # fmt: skip
        size = level(8, calc("*", calc("most", calc("size", rate), calc("size", coin)), 1.2))
        d.layout["xaxis2"] = axis("", showgrid=False, zeroline=False, anchor="y2")
        d.layout["yaxis2"] = axis("Difference (percent)", range=[calc("*", size, -1), size], anchor="x2", zerolinewidth=1.6)  # fmt: skip
        d.two_panels()
        whole = set(self.keywords) <= set(d.now_numbers)
        letters = ["foreign i", "own i", "fixed", "free", "a"] if whole else list(d.now_numbers)
        first = "i" if "i" in d.names else "R"
        tell = [
            goes(d, f"the {'' if first == 'i' else 'real '}interest rate of {self.place}", d.now(first), d.start(first), " percent"),
            if_positive(
                calc("-", minus(coin), 0.05),
                words("its coin loses ", tenth(minus(coin)), " percent of its value"),
                if_positive(calc("-", coin, 0.05), words("its coin gains ", tenth(coin), " percent"), "its coin keeps its value"),
            ),
            output(d, d.now("x")),
        ]  # fmt: skip
        notes = [{"moved": ["foreign i", "own i", "fixed", "free", "a"], "text": self._told(d)}] if whole else []
        still = "The interest rate abroad rises: move foreign i to 5. What must Islandia do? Then let the coin move, and look again."  # fmt: skip
        if not whole:
            still = "Raise the interest rate abroad. What happens to the coin, and what happens to output?"
        story = d.story([], [*both.letters, *letters], still, notes, tell=tell)
        story["inputs"] = [i for n, i in enumerate(story["inputs"]) if i not in story["inputs"][:n]]
        return d.finish(
            words("The coin of ", d.place(), " and the interest rate abroad"),
            story,
            d.sliders(letters),
            [*d.equation("R"), *d.equation("x")],
            "x = a − loans (R − r) − trade (R − foreign R). With a fixed coin, the last part is zero." if whole else "",
        )

    def _told(self, d: Drawing) -> dict:
        """What the island can choose, and which interest rate would bring its normal output."""
        fixed, free, x = d.now("fixed"), d.now("free"), d.now("x")
        same = calc("-", 0.0005, calc("size", d.now("i − own i")))  # positive when it has the rate that it wants
        calm = d.now("π + (a + loans × r + move × trade × foreign R) / (loans + move × trade)")
        helps = if_positive(
            calc("-", calc("size", x), 0.05),
            if_positive(calc("+", calm, 0.0005), words(" With own i = ", calm, ", its output would be normal."), " No interest rate above zero is low enough to bring its normal output."),
            "",
        )  # fmt: skip
        stuck = if_positive(
            same,
            if_positive(calc("-", calc("size", x), 0.05), "The coin is fixed and the border is open, so the bank cannot use its interest rate to help.", ""),
            "The coin is fixed and the border is open, so Islandia has to take the interest rate from abroad.",
        )  # fmt: skip
        return if_positive(
            free,
            if_positive(fixed, stuck, words("The value of the coin can change, so Islandia can choose its own interest rate.", helps)),
            if_positive(
                fixed,
                words("Islandia keeps its coin and its interest rate, but people cannot move their money freely.", helps),
                words("With limits at the border, savings cannot move the coin.", helps),
            ),
        )  # fmt: skip

    def _predicted(self, y, guess, first):
        if not {"R", "x"} <= set(self._values):
            return None
        return _own_graph(self, self._draw_rates(), y, guess, first)

    def _draw_prices(self) -> Graph:
        """The value of a coin for every price of the basket."""
        d = Drawing(self)
        change = calc("-", d.now("normal E"), d.start("normal E"))
        way = if_positive(change, "The coin is stronger.", if_positive(minus(change), "The coin is weaker.", ""))
        graph = d.curve("P", "normal E", notes=[{"moved": ["P", "foreign P"], "text": way}])
        graph._picture.title = words("What is a coin of ", d.place(), " worth?")
        graph._picture.story["still"] = (
            "All prices on the island double: move P to 4. How much of its value does the coin lose? Then move the prices abroad."
        )
        d.layout["xaxis"]["title"]["text"] = "Price of the basket on the island, P (coins)"
        d.layout["yaxis"]["title"]["text"] = "Value of a coin, E (notes)"
        return graph


USUAL = {"foreign i": 4, "own i": 4, "fixed": True, "free": True, "a": 0, "π": 2, "foreign π": 2, "loans": 2, "trade": 1, "r": 2, "c": 5, "P": 2, "foreign P": 200}  # fmt: skip


def currency(
    foreign: float = 4,
    own: float = 4,
    fixed: bool = True,
    free: bool = True,
    a: float = 0,
    inflation: float = 2,
    foreign_inflation: float = 2,
    loans: float = 2,
    trade: float = 1,
    r: float = 2,
    c: float = 5,
    prices: float = 2,
    foreign_prices: float = 200,
    name: str | None = None,
    country: str | None = None,
    other: str | None = None,
    since: int | None = None,
) -> Currency | RealCurrency:
    """What a coin is worth in notes, and what it costs to fix it: pm.currency().plot()

    pm.currency().plot("prices")                           what is a coin worth?
    pm.currency().plot("haircut")                          why is life cheap in a poor country?
    pm.currency().plot("jump")                             a coin falls at once and climbs back
    pm.currency().change(foreign=5).plot()                 the rate abroad rises, and the coin is fixed
    pm.currency(fixed=False).change(foreign=5).plot()      the same with a flexible coin
    pm.currency().plot("choice")                           both islands side by side
    pm.currency().plot("ways"), .plot("bill")              what a coin that moves does to spending
    pm.currency().plot("goals")                            three goals, and only two of them
    pm.currency().plot("box"), .plot("debt")               how a promise breaks, and debt in notes
    pm.currency(country="Japan").plot()                    the money of a real country, in dollars
    pm.currency().plot("world", country="Kenya")           do currencies follow prices?

    foreign, own: the interest rate abroad, and the one that the island wants
    fixed: True when the coin keeps its value
    free: True when money can cross the border
    a: a shock to demand
    inflation, foreign_inflation, r: inflation here and abroad, and the normal real interest rate
    loans, trade: what one point of interest takes away from output, through loans and through trade
    c: how much the coin changes, in percent, when the two real interest rates differ by 1
    prices, foreign_prices: the price of the same basket on the island (in coins) and abroad (in notes)
    country, other: real countries. since: the year in which their currencies are 100
    """
    numbers = {"foreign i": foreign, "own i": own, "fixed": fixed, "free": free, "a": a, "π": inflation, "foreign π": foreign_inflation}  # fmt: skip
    numbers |= {"loans": loans, "trade": trade, "r": r, "c": c, "P": prices, "foreign P": foreign_prices}
    if country is not None or other is not None or since is not None:
        if numbers != USUAL or country is None:
            raise ValueError('A real country has its own numbers, so write only pm.currency(country="Japan").')
        return real_currency(country, other, since, name)
    return fast(Currency, name or "Islandia", numbers)
