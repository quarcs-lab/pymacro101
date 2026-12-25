"""Models that move slowly through time: growth, saving, ideas, and debt."""

from __future__ import annotations

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import ALONG, BLUE, GRAY, INK, QUIET, axis
from pymacro101._model import Model
from pymacro101.models._make import fast


class Growth(Model):
    """Two economies that grow at different rates."""

    keywords = ("first", "second", "start")
    positive = ("start",)
    meaning = {
        "first": "growth of the first island, percent a year",
        "second": "growth of the second island, percent a year",
        "start": "first income of the second island",
        "y1": "income of the first island",
        "y2": "income of the second island",
    }
    rows = ["y1 = 100", "y2 = start", "Δy1 = first / 100 × y1", "Δy2 = second / 100 × y2"]
    axes = (("first", "y1"),)
    reach = {"first": (-1.0, 8.0), "second": (-1.0, 8.0), "start": (20.0, 200.0)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    years = 60

    def _draw_path(self) -> Graph:
        d = Drawing(self)
        d.shift = [i for i in self.inputs if i in self.keywords]
        d.time(["y1", "y2"], self.years, label="Income, first island in year 0 = 100")
        d.layout["annotations"] = []
        for y, color, name in (("y1", BLUE, "first"), ("y2", INK, "second")):
            d.note(self.years, d.now(y, year=self.years), name, color, xanchor="left", xshift=6)
        gap = calc("/", d.now("y2", year=self.years), d.now("y1", year=self.years))
        told = words(f"After {self.years} years, the second island has ", gap, " times the income of the first one.")
        story = d.story([], d.shift, told, [{"moved": d.shift, "text": told}])
        return d.finish("Two islands, two growth rates", story, d.sliders(d.shift), [], "", ratio="offer")


def growth(first: float = 1, second: float = 3, start: float = 100, years: int = 60) -> Growth:
    """Two islands that grow at different rates: pm.growth(1, 3).plot()

    first, second: the growth of each island, in percent a year
    start: the income of the second island in year 0. The first island has 100.
    years: how many years the graph shows
    """
    numbers = {"first": first, "second": second, "start": start}
    rows = ["y1 = 100", f"y2 = {float(start):.12g}", *Growth.rows[2:]]
    made = fast(Growth, "The two islands", numbers, rows)
    made.years = int(years)
    return made


class Saving(Model):
    """Tools that people save for, and tools that wear out."""

    keywords = ("A", "s", "d", "k")
    example = "Δk = s y − d k"
    positive = ("A", "s", "d", "k")
    parts = ("s", "d")
    meaning = {
        "A": "productivity",
        "s": "saving rate",
        "d": "share of tools that wear out",
        "k": "tools per person",
        "y": "income per person",
        "Δk": "new tools minus worn tools",
        "k*": "tools per person at rest",
        "y*": "income per person at rest",
        "c*": "income that each person can use at rest",
    }
    rows = ["y = A k^(1/3)", "Δk = s y − d k", "k* = (s A / d)^(3/2)", "y* = A × (k*)^(1/3)", "c* = (1 − s) × y*"]
    axes = (("k", "y"), ("s", "y*"), ("s", "k*"))
    reach = {"s": (0.02, 0.8), "d": (0.02, 0.3), "k": 3.0}
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "rest": "_draw_rest"}
    years = 60

    def _parts(self) -> tuple[str, str]:
        """What adds tools, and what takes them away: s y and d k."""
        line = next((x for x in self._lines if x.name == "Δk"), None)
        if line is None or not (isinstance(line.right, eq.Two) and line.right.sign == "-"):
            raise ValueError("This graph needs a line such as Δk = s y − d k.")
        return eq.text(line.right.left), eq.text(line.right.right)

    def _rest(self, d: Drawing, letter: str, **more) -> dict:
        """The value to which the economy goes. Without a line for it, it is the value after many years."""
        return d.now(letter + "*", **more) if letter + "*" in d.names else d.now(letter, year=1500, **more)

    def _draw_diagram(self) -> Graph:
        """New tools, worn tools, and the way to the resting point."""
        gain, loss = self._parts()
        d = Drawing(self, year=0)
        letters = d.needs("y", gain, loss)
        d.shift = [*letters, "equation"]
        new_rest, old_rest = self._rest(d, "k"), self._rest(d, "k", start=True)
        high = level(
            1.9 * max(d.value_of(old_rest), d.start_numbers["k"]), calc("*", calc("most", new_rest, d.now("k")), 1.12)
        )
        olds, news = [], []
        for source, color, name in ((gain, BLUE, "new tools"), (loss, INK, "worn tools")):
            mine = [i for i in d.needs(source) if i != "k"] + ["equation"]
            old, new = d.sweep("k", 0, high, source, start=True), d.sweep("k", 0, high, source)
            d.line(d.sweep("k", 0, high, "k"), old, GRAY, dash="dash", width=2, visible=when(mine, True, False))
            d.line(d.sweep("k", 0, high, "k"), new, color, f"k = %{{x:.3~g}}<br>{name} = %{{y:.3~g}}")
            olds.append(old)
            news.append(new)
        d.note(
            calc("*", high, 0.99),
            d.now(gain, at={"k": high}),
            f"new tools, {gain}",
            BLUE,
            xanchor="right",
            yanchor="top",
            yshift=-18,
        )
        d.note(
            calc("*", high, 0.8),
            d.now(loss, at={"k": calc("*", high, 0.8)}),
            f"worn tools, {loss}",
            INK,
            xanchor="right",
            yanchor="bottom",
            yshift=2,
            xshift=-4,
        )
        d.dot(
            old_rest,
            d.now(loss, start=True, at={"k": old_rest}),
            color=QUIET,
            hollow=True,
            hover=words("<b>start</b><br>resting point: k = ", old_rest),
            visible=when([i for i in d.shift if i != "k"], True, False),
        )
        d.dot(
            new_rest,
            d.now(loss, at={"k": new_rest}),
            words("rest: k = ", new_rest),
            "top left",
            INK,
            words("resting point<br>k = ", new_rest),
            hollow=True,
        )
        at = {"year": CLOCK}
        d.line(
            [d.now("k", **at)] * 2,
            [d.now(loss, **at), d.now(gain, **at)],
            ALONG,
            words("Δk = ", d.now(f"{gain} − ({loss})", **at)),
            width=6,
        )
        d.dot(d.now("k", **at), d.now(gain, **at), color=INK, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at)))
        d.layout["xaxis"] = axis(d.axis("k"), range=[0, high])
        d.layout["yaxis"] = axis("New tools and worn tools", range=d.range(olds, news, 1.1))
        d.time(["y"], self.years, panel="2", clock=True, rest=self._rest(d, "y"))
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        plus, minus = d.now(gain, **at), d.now(loss, **at)
        near = calc("-", calc("*", minus, 0.004), calc("size", calc("-", plus, minus)))
        first = words(
            "Year ", CLOCK, ": each person gets ", plus, " new tools and loses ", minus, ", ",
            if_positive(near, "so the island rests.", if_positive(calc("-", plus, minus), "so the number of tools grows.", "so the number of tools falls.")),
        )  # fmt: skip
        rest = {
            "now": self._rest(d, "y"),
            "start": self._rest(d, "y", start=True),
            "words": "income per person at rest",
            "plain": "income per person at rest",
        }
        story = d.story([rest], letters, "Press Play, or move a slider.", [], first)
        return d.finish(
            words("Saving, wear, and rest in ", d.place()),
            story,
            d.sliders(letters),
            [*d.equation("Δk"), *d.equation("k*")],
            f"new tools = {gain} &nbsp; and &nbsp; worn tools = {loss}",
            clock={"last": self.years, "unit": "year", "pace": 160},
        )

    def _draw_rest(self) -> Graph:
        """Income at rest for every saving rate, and the part that people can use."""
        if not {"y*", "c*"} <= set(self._values):
            raise ValueError("This graph needs a line for y* and a line for c*, such as c* = (1 − s) × y*.")
        graph = Drawing(self).curves(
            "s", ["y*", "c*"], title=words("Saving and income at rest in ", Drawing(self).place())
        )
        graph._picture.layout["yaxis"]["title"] = {"text": "Income per person at rest"}
        graph._picture.story["still"] = "People can use c* and save the rest. Which saving rate gives the highest c*?"
        return graph

    def _draw_path(self) -> Graph:
        """Income over the years."""
        d = Drawing(self)
        return d.path("y", self.years, rest=self._rest(d, "y"), ratio="offer")


def saving(A: float = 2, s: float = 0.2, d: float = 0.1, k: float = 8, name: str = "Islandia") -> Saving:
    """The model of saving: people save for new tools, and old tools wear out.

    pm.saving(k=1).plot()              the way back after a storm
    pm.saving().change(s=0.3).plot()   people save more
    pm.saving().plot("rest")           which saving rate is the best one?

    A: productivity
    s: saving rate, such as 0.2 for 20 percent of income
    d: share of tools that wear out each year
    k: tools per person in year 0. With the usual numbers, the island rests at k = 8.
    """
    return fast(Saving, name, {"A": A, "s": s, "d": d, "k": k})


class Ideas(Model):
    """Researchers find new ideas, and everybody can use every idea at the same time."""

    keywords = ("share", "z", "n", "power", "L", "A")
    example = "ΔA = z × share × L"
    positive = ("L", "A", "power")
    parts = ("share", "n")
    meaning = {
        "share": "share of people who do research",
        "z": "ideas found by one researcher in a year",
        "n": "growth of the number of people",
        "power": "how strongly ideas help production",
        "L": "number of people",
        "A": "number of ideas",
        "researchers": "number of researchers",
        "ΔA": "new ideas",
        "ΔL": "new people",
        "y": "income per person",
    }
    rows = ["researchers = share × L", "ΔA = z × researchers", "ΔL = n × L", "y = A^power × (1 − share)"]
    axes = (("share", "y"),)
    reach = {"share": (0.0, 0.5), "z": (0.0, 0.6), "n": (0.0, 0.03), "power": (0.1, 1.0)}
    graphs = {"path": "_draw_path"}
    years = 100

    def _draw_path(self) -> Graph:
        """Income over the years, beside the path of the start."""
        d = Drawing(self)
        at_once = {
            "now": d.now("y"),
            "start": d.start("y"),
            "words": "income per person in year 0",
            "plain": "income per person in year 0",
        }
        graph = d.path("y", self.years, ratio="offer", more=("n", "z", "share"))
        graph._picture.story["outcomes"].insert(0, at_once)
        graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] not in ("L", "A")]
        return graph


def ideas(
    share: float = 0.05,
    z: float = 0.2,
    n: float = 0.01,
    power: float = 1 / 3,
    L: float = 1000,
    A: float = 1000,
    name: str = "Islandia",
) -> Ideas:
    """The model of ideas: more researchers mean less income today, and faster new ideas.

    pm.ideas().plot()

    share: share of people who do research
    z: ideas found by one researcher in a year
    n: growth of the number of people, such as 0.01 for 1 percent a year
    power: how strongly ideas help production
    L, A: the number of people and of ideas in year 0
    """
    return fast(Ideas, name, {"share": share, "z": z, "n": n, "power": power, "L": L, "A": A})


class Debt(Model):
    """The debt of a government beside the income of its country."""

    keywords = ("debt", "deficit", "i", "g")
    example = "Δdebt = (i − g) × debt + deficit"
    positive = ()
    parts = ("deficit", "i", "g")
    meaning = {
        "debt": "debt as a share of GDP",
        "deficit": "deficit without interest, as a share of GDP",
        "i": "interest rate on the debt",
        "g": "growth rate of GDP",
        "Δdebt": "change of the debt ratio",
    }
    rows = ["Δdebt = (i − g) × debt + deficit"]
    axes = (("debt", "Δdebt"),)
    reach = {"debt": (0.0, 2.0), "deficit": (-0.04, 0.06), "i": (0.0, 0.1), "g": (0.0, 0.1)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    years = 40

    def _draw_path(self) -> Graph:
        """The debt ratio over the years."""
        d = Drawing(self)
        falls = calc("-", d.now("g"), d.now("i"))
        level_of_rest = calc("/", d.now("deficit"), falls)
        first = if_positive(
            falls,
            if_positive(
                level_of_rest,
                words("The debt ratio goes to ", level_of_rest, ", because income grows faster than interest."),
                "Income grows faster than interest, so the debt disappears.",
            ),
            if_positive(
                calc("+", calc("*", calc("-", d.now("i"), d.now("g")), d.now("debt")), d.now("deficit")),
                "The interest rate is not below the growth rate, so the debt ratio rises and does not stop.",
                "The government saves enough to keep the debt ratio from rising.",
            ),
        )
        return d.path("debt", self.years, more=("i", "g", "deficit"), first=first, still="")


def debt(debt: float = 0.6, deficit: float = 0.01, i: float = 0.03, g: float = 0.05, name: str = "Islandia") -> Debt:
    """The debt of a government over the years.

    pm.debt(debt=0.6, deficit=0.01, i=0.03, g=0.05).plot()

    debt: the debt in year 0, as a share of GDP. 0.6 is 60 percent.
    deficit: spending without interest minus taxes, as a share of GDP
    i: the interest rate, such as 0.03 for 3 percent
    g: the growth rate of GDP
    """
    return fast(Debt, name, {"debt": debt, "deficit": deficit, "i": i, "g": g})
