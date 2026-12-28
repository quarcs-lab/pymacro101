"""Models that move slowly through time: growth, saving, ideas, and debt."""

from __future__ import annotations

import copy

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, diamond
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, pick, when, words
from pymacro101._look import BLUE, GAP, INK, axis
from pymacro101._model import Model, Result, whole_number
from pymacro101._say import compared, goes, percent, tenth
from pymacro101._steps import both
from pymacro101._words import capital
from pymacro101.models._make import fast, plus_and_minus
from pymacro101.models.countries import RealGrowth, growth_world, ideas_world, real_growth, saving_world
from pymacro101.models.curvesteps import never_an_idea, rest_lesson, rest_steps, share_steps
from pymacro101.models.fourviews import gifts_graph
from pymacro101.models.pathsteps import growth_steps, ideas_path_steps, saving_path_steps
from pymacro101.models.savingsteps import saving_steps
from pymacro101.models.together import rename, two_ways


class Growth(Model):
    """Two economies that grow at different rates."""

    keywords = ("first", "second", "y2")
    arguments = {"y2": "start"}
    positive = ("y2",)
    meaning = {
        "first": "growth of the first island, percent a year",
        "second": "growth of the second island, percent a year",
        "y1": "income of the first island",
        "y2": "income of the second island in year 0",
        "Δy1": "new income of the first island in one year",
        "Δy2": "new income of the second island in one year",
        "gap": "how many times as rich the second island is",
    }
    rows = ["y1 = 100", "Δy1 = first / 100 × y1", "Δy2 = second / 100 × y2", "gap = y2 / y1"]
    axes = (("first", "y1"),)
    reach = {"first": (-1.0, 8.0), "second": (-1.0, 8.0), "y2": (20.0, 200.0)}
    graphs = {"path": "_draw_path", "world": "_draw_world"}
    speak = "level"
    main = "gap"
    years = 60
    names: tuple[str, str] | None = None  # the names of the islands, when a student gives them

    def _give_names(self, names: object) -> None:
        """Give both islands a name. The graph, the sliders, and the tables use it."""
        good = (
            isinstance(names, (list, tuple))
            and len(names) == 2
            and all(isinstance(i, str) and i.strip() for i in names)
        )
        if not good or names[0].strip() == names[1].strip():
            raise ValueError('Write two different names in square brackets, such as names=["Islandia", "Mainland"].')
        self.names = names[0].strip(), names[1].strip()
        for letter, words_ in self.meaning.items():
            for old, new in zip(("the first island", "the second island"), self.names, strict=True):
                words_ = words_.replace(old, new)
            self.meaning[letter] = words_
        self.name = self.place = " and ".join(self.names)

    @property
    def when(self) -> int:  # a prediction about two islands is about the last year of the graph
        return self.years

    def _draw_world(self, country: str = "South Korea") -> Graph:
        """Income of real countries in 1950 and later."""
        return growth_world(country)

    def _predicted(self, y, guess, first):
        if y != "gap":
            return None
        # the income that the second island would have with the predicted gap
        income = calc("*", Drawing(self).now("y1", year=self.years), guess) if guess is not None else None
        graph = self._draw_path(() if income is None else (income,))
        graph._picture.story |= {"first": first, "still": "", "notes": []}
        if income is not None:
            mark = diamond(self.years, income, y, guess) | {"textposition": "middle left"}
            graph._picture.data.append(mark)
        return graph

    def _draw_path(self, also: tuple = ()) -> Graph:
        d = Drawing(self)
        d.shift = [i for i in self.inputs if i in self.keywords]
        one = self.names[0] if self.names else "first island"
        d.time(["y1", "y2"], self.years, label=f"Income, {one} in year 0 = 100", also=also)
        y1, y2 = d.now("y1", year=self.years), d.now("y2", year=self.years)
        # two names that would stand on top of each other move apart
        close = calc("-", calc("*", calc("most", y1, y2), 0.07), calc("size", calc("-", y2, y1)))
        above = calc("-", y1, y2)  # with equal incomes, the second name stands above the first one
        labels_ = self.names or ("first", "second")
        for note, name, up in zip(d.layout["annotations"], labels_, (9, -9), strict=True):
            note |= {"text": name, "yshift": if_positive(close, if_positive(above, up, -up), 0)}
        d.layout["margin"]["r"] = max(d.layout["margin"].get("r", 0), 26 + 8 * max(len(i) for i in labels_))
        gap = calc("/", y2, y1)
        one, two = self.names or ("the first one", "the second island")
        both = " and ".join(self.names) if self.names else "both islands"
        after = f"After {self.years} years, "
        told = if_positive(
            calc("-", 0.005, calc("size", calc("-", gap, 1))),
            after + both + " have the same income.",
            if_positive(
                calc("-", gap, 1),
                words(after, two, " has ", gap, " times the income of ", one, "."),
                words(after, two, " has only ", tenth(percent(gap)), " percent of the income of ", one, "."),
            ),
        )
        still = words(told, " ", self._question())
        story = d.story([], d.shift, still, [{"moved": d.shift, "text": told}])
        title = capital(" and ".join(self.names)) if self.names else "Two islands"
        if self._as_taught():
            growth_steps(d, self.names or ("the first island", "the second island"), self.years)
        return d.finish(f"{title}, two growth rates", story, d.sliders(d.shift), [], "", ratio="offer")

    def _question(self) -> str:
        """What a student can look for in this graph."""
        if self.second == 3:
            return "What if it grows by only 2 percent? Move second."
        if self.y2 == 100 and self.first == self.second:
            return "What if one of them grows faster? Predict the gap, and then move second."
        first, second = 100 * (1 + self.first / 100) ** self.years, self.y2 * (1 + self.second / 100) ** self.years
        if (self.y2 - 100) * (second - first) < 0:
            return "On the way, the lines cross. In which year? Point at the lines."
        return "What makes the gap smaller? Move one slider at a time."


def growth(
    first: float = 1,
    second: float = 3,
    start: float = 100,
    years: int = 60,
    country: str | None = None,
    other: str | None = None,
    since: int | None = None,
    names: list[str] | None = None,
) -> Growth | RealGrowth:
    """Two islands that grow at different rates: pm.growth(1, 3).plot()

    pm.growth(country="South Korea", other="Ghana").plot()   two real countries since 1870
    pm.growth(country="Japan", other="Bolivia", since=1950).plot()
    pm.growth().plot("world", country="Japan")               who became rich since 1950?

    first, second: the growth of each island, in percent a year
    start: the income of the second island in year 0. The first island has 100.
    years: how many years the graph shows
    names: your own names for the islands, such as names=["Islandia", "Mainland"]
    country, other: real countries. You look for the steady growth that brings the first one to its income of today.
    since: the first year of the graph with real countries
    """
    if country is not None or other is not None:
        if (first, second, start, years) != (1, 3, 100, 60) or names is not None or country is None:
            raise ValueError('Real countries come alone: pm.growth(country="South Korea", other="Ghana").')
        return real_growth(country, other, since)
    if since is not None:
        raise ValueError('A first year needs a real country: pm.growth(country="Japan", since=1950).')
    made = fast(Growth, "two islands", {"first": first, "second": second, "y2": start})
    made.years = whole_number(years)
    if names is not None:
        made._give_names(names)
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
        "d": "depreciation rate",
        "k": "tools per person",
        "y": "income per person",
        "Δk": "change in tools",
        "k*": "tools per person at rest",
        "y*": "income per person at rest",
        "c*": "consumption per person at rest",
    }
    rows = ["y = A k^(1/3)", "Δk = s y − d k", "k* = (s A / d)^(3/2)", "y* = A × (k*)^(1/3)", "c* = (1 − s) × y*"]
    axes = (("k", "y"), ("s", "y*"), ("s", "k*"))
    reach = {"s": (0.02, 0.8), "d": (0.02, 0.3), "k": 3.0}
    graphs = {
        "diagram": "_draw_diagram",
        "gifts": "_draw_gifts",
        "path": "_draw_path",
        "rest": "_draw_rest",
        "world": "_draw_world",
    }
    years = 60
    when = "rest"

    def _draw_world(self, country: str = "Japan") -> Graph:
        """The first income of real countries, and their growth."""
        return saving_world(country)

    def compare(self, *others) -> Result:
        """Several islands side by side. With pm.ideas(), the graph shows growth that fades and growth that goes on."""
        if len(others) == 1 and isinstance(others[0], Ideas):
            return two_ways(others[0], self)
        return super().compare(*others)

    def _warning(self) -> str:
        """Another equation for income or for the tools needs another k*, because its line does not follow by itself."""
        if not {"k*", "Δk"} <= set(self._values) or "k" not in self._numbers:
            return ""
        try:
            there = self.change(k=self["k*"])
            left = there["Δk"]
        except (ValueError, ZeroDivisionError, OverflowError):
            return ""
        if abs(left) <= 0.01 * max(abs(self["k*"]) * self._numbers.get("d", 0.1), 1e-9):
            return ""
        return "But tools do not rest at this k*: it comes from another equation. Give k* and y* new lines too, or watch where the years lead."

    def solve(self) -> Result:
        result = super().solve()
        if (more := self._warning()) not in result.text:
            result.text = f"{result.text} {more}".strip()
        return result

    def _plot(self, graph, x, y) -> Graph:
        made = super()._plot(graph, x, y)
        if graph != "world" and (more := self._warning()):
            story = made._picture.story
            still = words(story["still"], " ", more) if story["still"] else more
            made._picture.story = story | {"still": still, "notes": [*story["notes"], {"moved": [i["letter"] for i in story["inputs"]], "text": more}]}
        return made

    def _parts(self) -> tuple[str, str]:
        """What adds tools, and what takes them away: s y and d k."""
        return plus_and_minus(self, "Δk")

    def _rest(self, d: Drawing, letter: str, **more) -> dict:
        """The value to which the economy goes. Without a line for it, it is the value after many years."""
        if letter + "*" in d.names:
            return d.now(letter + "*", **more)
        return if_positive(self._rests(d, **more), d.now(letter, year=1500, **more), d.now(letter, year=0, **more))

    def _rests(self, d: Drawing, **more) -> dict | None:
        """Positive when the tools do not change any more after many years. With y = A k, they never rest."""
        if "k*" in d.names:
            return None
        k, change = (d.now(i, year=1500, **more) for i in ("k", "Δk"))
        still = calc("-", calc("*", calc("most", calc("size", k), 1e-3), 1e-3), calc("size", change))
        return if_positive(self._lost(d, **more), -1, still)

    @staticmethod
    def _lost(d: Drawing, **more) -> dict:
        """Positive when nearly all tools are gone after many years, and the rest still falls. With y = A k, this can happen."""
        k, change, first = d.now("k", year=1500, **more), d.now("Δk", year=1500, **more), d.now("k", year=0, **more)
        falls = if_positive(calc("-", calc("*", first, 1e-12), k), 1, calc("-", calc("*", change, -1), calc("*", k, 1e-6)))
        return both(calc("-", calc("*", first, 0.01), k), falls)

    def _draw_diagram(self) -> Graph:
        """New tools, worn tools, and the way to the resting point."""
        gain, loss = self._parts()
        d = Drawing(self, year=0)
        letters = d.needs("y", gain, loss)
        d.shift = [*letters, "equation"]
        new_rest, old_rest = self._rest(d, "k"), self._rest(d, "k", start=True)
        rests, rested = self._rests(d), self._rests(d, start=True)
        far_k = new_rest if rests is None else if_positive(rests, new_rest, d.now("k", year=self.years))
        shown, shown_old = ({} if i is None else {"visible": if_positive(i, True, False)} for i in (rests, rested))
        high = level(
            1.9 * max(d.value_of(old_rest), d.start_numbers["k"]), calc("*", calc("most", far_k, d.now("k")), 1.12)
        )
        d.timed = d.brief = True
        height, pairs = d.range([d.sweep("k", 0, high, i, start=True) for i in (gain, loss)], [d.sweep("k", 0, high, i) for i in (gain, loss)], 1.1), []  # fmt: skip
        for source, color, name in ((gain, BLUE, "new tools"), (loss, INK, "worn tools")):
            hover = f"k = %{{x:.3~g}}<br>{name} = %{{y:.3~g}}"
            pairs.append(d.pair("", source, source, "k", (0, high), height[1], color, name, hover, pivot=high if color == BLUE else 0, straight=color == INK, even=False, rides=False))  # fmt: skip
        crowded = calc("-", new_rest, calc("*", high, 0.65))  # the names leave the place where the lines cross
        far, near = calc("*", high, if_positive(crowded, 0.4, 0.99)), calc("*", high, if_positive(crowded, 0.3, 0.8))
        with d.part("tags"):
            d.beside(pairs[0], far, calc("*", high, 0.99), if_positive(crowded, 1, -1))
            d.beside(pairs[1], near, calc("*", high, if_positive(crowded, 0.3, 0.99)), if_positive(crowded, -1, 1), if_positive(crowded, "left", "right"))
        spot = d.now(loss, at={"k": new_rest})
        with d.part("was"):
            d.old_dot(old_rest, d.start(loss, at={"k": old_rest}), (new_rest, spot), symbol="square", hover=words("resting point: k = ", old_rest), **shown_old)  # fmt: skip
        left = calc("-", new_rest, calc("*", high, 0.5))
        with d.part("rest"):
            d.line([new_rest] * 2, [0, spot], INK, width=1.4, dash="dot", **shown)
            d.mark(new_rest, spot, hover=words("resting point<br>k = ", new_rest), **shown)
            d.note(
                new_rest,
                0,
                words("rest: k = ", new_rest) if rests is None else if_positive(rests, words("rest: k = ", new_rest), ""),
                yanchor="bottom",
                yshift=3,
                xanchor=if_positive(left, "right", "left"),
                xshift=if_positive(left, -4, 4),
            )
        at = {"year": CLOCK}
        with d.part("gap"):
            d.line(
                [d.now("k", **at)] * 2,
                [d.now(loss, **at), d.now(gain, **at)],
                GAP,
                words("Δk = ", d.now(f"{gain} − ({loss})", **at)),
                width=6,
            )
        with d.part("point"):
            d.dot(d.now("k", **at), d.now(gain, **at), color=INK, hover=words("year ", CLOCK, "<br>k = ", d.now("k", **at)))
        d.layout["xaxis"] = axis(d.axis("k"), range=[0, high])
        d.layout["yaxis"] = axis("New tools and worn tools", range=height)
        d.time(["y"], self.years, panel="2", clock=True, rest=self._rest(d, "y"), rests=rests)
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        if self._as_taught():
            saving_steps(d, *pairs, (old_rest, new_rest), (d.start("y*"), d.now("y*")), high, height[1])
        plus, minus = d.now(gain, **at), d.now(loss, **at)
        near = calc("-", calc("*", minus, 0.004), calc("size", calc("-", plus, minus)))
        first = words(
            "Year ", CLOCK, ": each person gets ", plus, " new tools and loses ", minus, ", ",
            if_positive(near, "so the island rests.", if_positive(calc("-", plus, minus), "so the number of tools grows.", "so the number of tools falls.")),
        )  # fmt: skip
        at_rest = self._rest(d, "y"), self._rest(d, "y", start=True)
        tell = [goes(d, "income per person at rest", *at_rest)]
        if rests is not None:
            never = words("the island finds no resting point, even after 1,500 years, because income ", if_positive(d.now("Δk", year=self.years), "keeps growing", "keeps falling"))  # fmt: skip
            again = words("the island now finds a resting point, with an income per person of ", at_rest[0])
            gone = "the island loses all its tools in the end, and income per person comes closer and closer to 0"
            tell = [if_positive(self._lost(d), gone, if_positive(rests, if_positive(rested, tell[0], again), never))]
        still = "Press Play. Then move s: does more saving bring growth forever?"
        story = d.story([], letters, still, [], first, tell)
        return d.finish(
            words("Saving, wear, and rest in ", d.place()),
            story,
            d.sliders(letters),
            [*d.equation("Δk"), *d.equation("k*")],
            f"new tools = {gain} &nbsp; and &nbsp; worn tools = {loss}",
            clock={"last": self.years, "unit": "year", "pace": 160},
        )

    guides = {"gifts": 'The guide tells the story of pm.saving() and of pm.saving().change(s=0.8). Leave out guide=True for other numbers, and move the sliders.'}  # fmt: skip

    def _draw_gifts(self) -> Graph:
        """Two islands with the same income on the first day: one got tools, and the other one got ideas."""
        return gifts_graph(self)

    def _draw_rest(self) -> Graph:
        """Income at rest for every saving rate, and the part that people can consume."""
        if not {"y*", "c*"} <= set(self._values):
            raise ValueError("This graph needs a line for y* and a line for c*, such as c* = (1 − s) × y*.")
        d = Drawing(self)
        notes = []
        if self._as_taught():
            d.needs("s", "y*", "c*")
            rest_steps(d)
            notes = [{"moved": ["s"], "text": when(["A", "d", "equation"], "", rest_lesson(d))}]
        graph = d.curves("s", ["y*", "c*"], notes=notes, title=words("Saving and income at rest in ", d.place()))
        graph._picture.layout["yaxis"]["title"] = {"text": "Income per person at rest"}
        graph._picture.story["still"] = "People can consume c* and save the rest. Which saving rate gives the highest c*?"
        return graph

    def _draw_path(self) -> Graph:
        """Income over the years."""
        d = Drawing(self)
        if self._as_taught():
            saving_path_steps(d, self._rest(d, "y"), d.start("y*") if "y*" in d.names else self._rest(d, "y", start=True), self.years)
        return d.path(
            "y",
            self.years,
            rest=self._rest(d, "y"),
            rests=self._rests(d),
            ratio="offer",
            still="Does income keep growing, or does it come to rest? Move s, and then k.",
            room=d.twice_the_first("y", self.years),
        )


def saving(A: float = 2, s: float = 0.2, d: float = 0.1, k: float = 8, name: str = "Islandia") -> Saving:
    """The model of saving: people save for new tools, and old tools wear out.

    pm.saving(k=1).plot()              the way back after a storm
    pm.saving().change(s=0.3).plot()   people save more
    pm.saving().change(s=0.3).plot(steps=True)    the same change in small steps, year after year
    pm.saving(k=1).plot("path")        income over the years
    pm.saving().plot("gifts", guide=True)      two islands: one gets tools, and the other one gets ideas
    pm.saving().plot("rest")           which saving rate gives people the most to consume at rest?
    pm.saving().plot("world")          do poor countries catch up?

    A: productivity
    s: saving rate, such as 0.2 for 20 percent of income
    d: depreciation rate, the share of tools that wear out each year
    k: tools per person in year 0. With the usual numbers, the island rests at k = 8.
    The number of people stays the same. With more people every year, new people also need tools.
    """
    return fast(Saving, name, {"A": A, "s": s, "d": d, "k": k})


class Ideas(Model):
    """Researchers find new ideas, and everybody can use every idea at the same time."""

    keywords = ("share", "z", "n", "γ", "L", "A")
    arguments = {"γ": "gamma"}
    also = {"power": "γ"}
    example = "ΔA = z × share × L"
    positive = ("L", "A", "γ")
    parts = ("share", "n")
    limits = {"share": (0, 0.99, "It is the part of the people who do research, so it goes from 0 to 1.")}
    meaning = {
        "share": "share of researchers",
        "z": "new ideas of one researcher",
        "n": "growth of the number of people",
        "γ": "how much ideas matter for output",
        "L": "number of people",
        "A": "number of ideas",
        "researchers": "number of researchers",
        "ΔA": "new ideas",
        "ΔL": "new people",
        "y": "income per person",
        "A*": "number of ideas on the path of steady growth",
        "y*": "income per person on the path of steady growth",
    }
    rows = ["researchers = share × L", "ΔA = z × researchers", "ΔL = n × L", "y = A^γ × (1 − share)"]
    axes = (("share", "y"),)
    reach = {"share": (0.0, 0.5), "z": (0.0, 2.0), "n": (0.0, 0.03), "γ": (0.1, 1.0)}
    graphs = {"path": "_draw_path", "share": "_draw_share", "world": "_draw_world"}
    years = 100
    when = 100

    def compare(self, *others) -> Result:
        """Several islands side by side. With pm.saving(k=1), the graph shows growth that fades and growth that goes on."""
        if len(others) == 1 and isinstance(others[0], Saving):
            return two_ways(self, others[0])
        return super().compare(*others)

    def _draw_path(self) -> Graph:
        """Income over the years, beside the path of the start."""
        d = Drawing(self)
        old, new = d.years(self.years, "y", start=True), d.years(self.years, "y")
        low, high = calc("sum", calc("above", old, new)), calc("sum", calc("above", new, old))

        def first_and_then(years: dict, other: dict, word: str, later: str, end: dict) -> dict:
            """How long the new path is on the side where it begins. `end` is positive when it ends on the other side. With another n as well, the path can come back."""
            turn = words(f"The new path is {word} for ", years, if_positive(calc("-", years, 1), " years", " year"), f", and then it is {later}.")  # fmt: skip
            back = words(f"The new path is first {word}, then {later} for ", other, if_positive(calc("-", other, 1), " years", " year"), f", and then {word} again.")  # fmt: skip
            return if_positive(calc("-", other, 0.5), if_positive(end, turn, back), f"In all {self.years} years, the new path is {word}.")

        above = calc("-", calc("last", new), calc("last", old))
        falls = calc("-", pick(0, old), pick(0, new))
        rises = calc("-", pick(0, new), pick(0, old))
        text = if_positive(calc("-", falls, 1e-9), first_and_then(low, high, "lower", "higher", above), if_positive(calc("-", rises, 1e-9), first_and_then(high, low, "higher", "lower", calc("*", above, -1)), ""))  # fmt: skip
        notes = [{"moved": ["share"], "text": text}]
        tell = [
            compared("income today", d.now("y"), d.start("y")),
            compared(f"income after {self.years} years", calc("last", new), calc("last", old)),
        ]
        still = "Move share: more people look for new ideas, and fewer people make goods. What happens today, and what happens later?"
        room = d.twice_the_first("y", self.years)
        if self._as_taught():
            ideas_path_steps(d, self.years)
        graph = d.path(
            "y", self.years, ratio="offer", more=("n", "z", "share"), notes=notes, still=still, tell=tell, room=room
        )
        graph._picture.sliders = [s for s in graph._picture.sliders if s["letter"] not in ("L", "A", "γ")]
        return graph

    def _with_path(self) -> Ideas:
        """The same model with two more lines: ideas and income on the path of steady growth."""
        if {"A*", "y*"} <= set(self._values):
            return self
        self._need("share", "ΔA", "ΔL", "y")
        if self._numbers.get("n", 0) <= 0:
            raise ValueError("This graph needs a number of people that grows, so n has to be larger than zero. With n = 0, no path of steady growth exists.")  # fmt: skip
        found, income = (next(x for x in self._lines if x.name == i).right for i in ("ΔA", "y"))
        if "A" in Drawing(self).needs("ΔA"):
            raise ValueError(
                "This graph needs new ideas that do not depend on the old ones, such as ΔA = z × share × L."
            )
        made = copy.copy(self)
        star = eq.text(eq.Two("/", found, eq.Name("n")))
        made._read("\n".join([self._text(), f"A* = {star}", f"y* = {eq.text(rename(income, {'A': 'A*'}))}"]))
        made._before = self._before._with_path() if self._before is not None else None
        return made

    def _draw_share(self) -> Graph:
        """Income of this year for every share of researchers: as it is, and if the island had always had this share."""
        made = self._with_path()
        d = Drawing(made)
        letters = [i for i in ("share", "z", "n", "γ") if i in made._numbers]
        d.shift = [i for i in letters if i != "share"] + ["equation"]
        d.needs("share", "y", "y*")
        xs = d.sweep("share", 0, 1, "share", 200)
        today, later, old = (d.sweep("share", 0, 1, i, 200, **more) for i, more in (("y", {}), ("y*", {}), ("y*", {"start": True})))  # fmt: skip
        fine = d.sweep("share", 0, 1, "y*", 1000, even=True)
        best, top = calc("where", fine, d.sweep("share", 0, 1, "share", 1000, even=True)), calc("max", fine)
        hover = "share = %{x:.3~g}<br>income "
        always = "this year, if the share had always been like this"
        was_today, was_best = d.sweep("share", 0, 1, "y", 200, start=True), d.sweep("share", 0, 1, "y*", 1000, even=True, start=True)  # fmt: skip
        d.old(xs, was_today, today, INK, f"{hover}this year: %{{y:.3~g}}")
        d.old(xs, old, later, BLUE, f"{hover}{always}: %{{y:.3~g}}")
        d.line(xs, today, INK, f"{hover}this year: %{{y:.3~g}}", width=2)
        d.line(xs, later, BLUE, f"{hover}{always}: %{{y:.3~g}}")
        d.line([best, best], [0, top], INK, width=1.4, dash="dot")
        d.old_dot(calc("where", was_best, d.sweep("share", 0, 1, "share", 1000, even=True)), calc("max", was_best), (best, top), symbol="square", hover="the highest income in the long run")  # fmt: skip
        for y, color in (("y", INK), ("y*", BLUE)):
            d.old_dot(d.start("share"), d.start(y), (d.now("share"), d.now(y)), color)
        some = calc("-", top, 1e-9)  # without new ideas, the long run brings nothing, and no share is the best one
        d.mark(best, top, hover=words("the highest income in the long run<br>share = ", best, "<br>income = ", top), visible=if_positive(some, True, False))
        # the number of the best share appears after the first move, so that students can find it
        d.note(
            best,
            0,
            when(letters, if_positive(some, words("best: share = ", best), ""), ""),
            yanchor="bottom",
            yshift=3,
            xanchor="left",
            xshift=5,
        )
        for y, color, name in (("y", INK, "this year"), ("y*", BLUE, always)):
            d.dot(d.now("share"), d.now(y), color=color, hover=words("share = ", d.now("share"), f"<br>income {name} = ", d.now(y)))  # fmt: skip
        for at, line, color, name in ((0.55, "y", INK, "this year"), (0.7, "y*", BLUE, "in the long run")):
            d.note(at, d.now(line, at={"share": at}), name, color, xanchor="left", yanchor="bottom", xshift=4, yshift=2)
        d.layout["xaxis"] = axis(d.axis("share"), range=[0, 1])
        d.layout["yaxis"] = axis("Income per person", range=d.range([d.sweep("share", 0, 1, "y", start=True), old], [today, later], 1.12))  # fmt: skip
        d.layout["margin"] |= {"r": 20}
        near = calc("-", 0.0051, calc("size", calc("-", d.now("share"), best)))
        found = calc("-", d.now("z × share"), 1e-9)  # with no new ideas, nothing grows, and nobody forgets the old ideas
        none = words("Nobody finds new ideas now, so income stays at ", d.now("y"), ". ", never_an_idea(d))


        def alone(text: str) -> dict:  # the growth of income also depends on the other numbers
            return when(["share", "z", "γ", "L", "A", "equation"], "", text)

        notes = [
            {"moved": ["share"], "text": if_positive(both(near, found), "No other share gives more income in the long run.", "")},
            {"moved": ["share", "z"], "text": if_positive(found, "", none)},
            {"moved": ["n"], "text": if_positive(found, if_positive(
                calc("-", d.now("n"), d.start("n")),
                words("With people who always grew faster in number, researchers had less time to collect ideas.", alone(" But from now on income grows faster, and in the end this makes it higher. The graph over the years shows this.")),
                words("With people who always grew more slowly in number, researchers had more time to collect ideas.", alone(" But from now on income grows more slowly, and in the end this makes it lower. The graph over the years shows this.")),
            ), "")},
        ]
        if "γ" in letters:
            notes.append({"moved": ["γ"], "text": if_positive(some, "The best share depends on how much ideas matter for output.", "")})
        if self._as_taught():
            share_steps(d)
        like_this = "income on an island that was always like this"
        had = calc("-", d.start("y*"), 1e-9)
        always_so = if_positive(had, compared(like_this, d.now("y*"), d.start("y*")), words(like_this, " is ", d.now("y*"), if_positive(calc("-", d.now("y*"), 1e-9), ", and not 0", ", as before")))
        # share and z lift the whole path, so the distance today is also the distance later. Another n or γ changes its slope.
        tell = [
            compared("income this year", d.now("y"), d.start("y")),
            when(["n", "γ", "equation"], always_so, if_positive(both(found, had), compared("income in the long run", d.now("y*"), d.start("y*")), always_so)),
        ]
        still = "Which share gives the highest income this year, and which one in the long run? Move share, and watch both points."
        # n moves this curve down and later income up, so only the graph over the years has a slider for it
        same_n = d.now_numbers.get("n") == d.start_numbers.get("n")
        sliders = d.sliders([i for i in letters if i != "n" or not same_n], ("share",))
        for s in sliders:
            if s["letter"] == "n":  # without more people, no path of steady growth exists
                s["values"], s["least"] = [v for v in s["values"] if v > 0], 0.0001
        return d.finish(
            words("How many researchers? Income per person in ", d.place()),
            d.story([], letters, still, notes, None, tell),
            sliders,
            [*d.equation("A*"), *d.equation("y*")],
            "in the long run: income this year, if the island had always had this share of researchers",
        )

    def _draw_world(self, country: str = "South Korea") -> Graph:
        """Researchers, income, and growth in real countries."""
        return ideas_world(country)


def ideas(
    share: float = 0.05,
    z: float = 0.5,
    n: float = 0.02,
    gamma: float = 1 / 3,
    L: float = 100,
    A: float = 125,
    name: str = "Islandia",
    power: float | None = None,
) -> Ideas:
    """The model of ideas: more researchers mean less income today, and faster new ideas.

    pm.ideas().plot()                           what happens when more people do research?
    pm.ideas().plot("share")                    how many people should do research?
    pm.ideas().plot("world")                    did real countries with more researchers grow faster?
    pm.ideas().compare(pm.saving(k=1)).plot()   growth that goes on, beside growth that fades

    share: share of researchers, the people who look for new ideas instead of making goods
    z: new ideas of one researcher in a year
    n: growth of the number of people, such as 0.02 for 2 percent a year
    gamma: how much ideas matter for output. It is the power of A in y = A^γ × (1 − share). You can also write power.
    L, A: the number of people and of ideas in year 0. With the usual numbers, growth is steady from the start.
    """
    return fast(Ideas, name, {"share": share, "z": z, "n": n, "γ": gamma if power is None else power, "L": L, "A": A})
