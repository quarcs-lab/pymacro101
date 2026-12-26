"""Models that move slowly through time: growth, saving, ideas, and debt."""

from __future__ import annotations

import copy

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, diamond
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, pick, when, words
from pymacro101._look import BLUE, GAP, GRAY, INK, QUIET, axis
from pymacro101._model import Model, Result, whole_number
from pymacro101._say import compared, goes, percent, tenth
from pymacro101._words import capital
from pymacro101.models._make import fast, plus_and_minus
from pymacro101.models.countries import RealGrowth, growth_world, ideas_world, real_growth, saving_world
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
    graphs = {"diagram": "_draw_diagram", "path": "_draw_path", "rest": "_draw_rest", "world": "_draw_world"}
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

    def _parts(self) -> tuple[str, str]:
        """What adds tools, and what takes them away: s y and d k."""
        return plus_and_minus(self, "Δk")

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
        crowded = calc("-", new_rest, calc("*", high, 0.65))  # the names leave the place where the lines cross
        far, near = calc("*", high, if_positive(crowded, 0.4, 0.99)), calc("*", high, if_positive(crowded, 0.5, 0.8))
        d.note(
            far,
            d.now(gain, at={"k": far}),
            f"new tools, {gain}",
            BLUE,
            xanchor="right",
            yanchor=if_positive(crowded, "bottom", "top"),
            yshift=if_positive(crowded, 6, -18),
        )
        d.note(
            near,
            d.now(loss, at={"k": near}),
            f"worn tools, {loss}",
            INK,
            xanchor=if_positive(crowded, "left", "right"),
            yanchor=if_positive(crowded, "top", "bottom"),
            yshift=if_positive(crowded, -2, 2),
            xshift=if_positive(crowded, 4, -4),
        )
        d.dot(
            old_rest,
            d.now(loss, start=True, at={"k": old_rest}),
            color=QUIET,
            hollow=True,
            hover=words("<b>start</b><br>resting point: k = ", old_rest),
            visible=when([i for i in d.shift if i != "k"], True, False),
        )
        d.line([new_rest] * 2, [0, d.now(loss, at={"k": new_rest})], INK, width=1.4, dash="dot")
        d.dot(
            new_rest,
            d.now(loss, at={"k": new_rest}),
            hover=words("resting point<br>k = ", new_rest),
            hollow=True,
        )
        left = calc("-", new_rest, calc("*", high, 0.5))
        d.note(
            new_rest,
            0,
            words("rest: k = ", new_rest),
            yanchor="bottom",
            yshift=3,
            xanchor=if_positive(left, "right", "left"),
            xshift=if_positive(left, -4, 4),
        )
        at = {"year": CLOCK}
        d.line(
            [d.now("k", **at)] * 2,
            [d.now(loss, **at), d.now(gain, **at)],
            GAP,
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
        tell = [goes(d, "income per person at rest", self._rest(d, "y"), self._rest(d, "y", start=True))]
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
        return d.path(
            "y",
            self.years,
            rest=self._rest(d, "y"),
            ratio="offer",
            still="Does income keep growing, or does it come to rest? Move s, and then k.",
            room=d.twice_the_first("y", self.years),
        )


def saving(A: float = 2, s: float = 0.2, d: float = 0.1, k: float = 8, name: str = "Islandia") -> Saving:
    """The model of saving: people save for new tools, and old tools wear out.

    pm.saving(k=1).plot()              the way back after a storm
    pm.saving().change(s=0.3).plot()   people save more
    pm.saving().plot("rest")           which saving rate is the best one?
    pm.saving().plot("world")          do poor countries catch up?

    A: productivity
    s: saving rate, such as 0.2 for 20 percent of income
    d: depreciation rate, the share of tools that wear out each year
    k: tools per person in year 0. With the usual numbers, the island rests at k = 8.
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

        def first_and_then(years: dict, other: dict, word: str, later: str) -> dict:
            """How long the new path is on the side where it begins. It crosses the old path once at most."""
            turn = words(f"The new path is {word} for ", years, if_positive(calc("-", years, 1), " years", " year"), f", and then it is {later}.")  # fmt: skip
            return if_positive(calc("-", other, 0.5), turn, f"The new path stays {word}.")

        falls = calc("-", pick(0, old), pick(0, new))
        rises = calc("-", pick(0, new), pick(0, old))
        text = if_positive(calc("-", falls, 1e-9), first_and_then(low, high, "lower", "higher"), if_positive(calc("-", rises, 1e-9), first_and_then(high, low, "higher", "lower"), ""))  # fmt: skip
        notes = [{"moved": ["share"], "text": text}]
        tell = [
            compared("income today", d.now("y"), d.start("y")),
            compared(f"income after {self.years} years", calc("last", new), calc("last", old)),
        ]
        still = "Move share: more people look for new ideas, and fewer people make goods. What happens today, and what happens later?"
        room = d.twice_the_first("y", self.years)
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
        """Income for every share of researchers: this year, and after a long time with this share."""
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
        d.line(xs, old, GRAY, f"<b>start</b><br>{hover}in the long run: %{{y:.3~g}}", dash="dash", visible=when(d.shift, True, False))  # fmt: skip
        d.line(xs, today, INK, f"{hover}this year: %{{y:.3~g}}", width=2)
        d.line(xs, later, BLUE, f"{hover}in the long run: %{{y:.3~g}}")
        d.line([best, best], [0, top], INK, width=1.4, dash="dot")
        d.dot(best, top, hover=words("the highest income in the long run<br>share = ", best, "<br>income = ", top), hollow=True)  # fmt: skip
        # the number of the best share appears after the first move, so that students can find it
        d.note(
            best,
            0,
            when(letters, words("best: share = ", best), ""),
            yanchor="bottom",
            yshift=3,
            xanchor="left",
            xshift=5,
        )
        for y, color, name in (("y", INK, "this year"), ("y*", BLUE, "in the long run")):
            d.dot(d.now("share"), d.now(y), color=color, hover=words("share = ", d.now("share"), f"<br>income {name} = ", d.now(y)))  # fmt: skip
        for at, line, color, name in ((0.55, "y", INK, "this year"), (0.7, "y*", BLUE, "in the long run")):
            d.note(at, d.now(line, at={"share": at}), name, color, xanchor="left", yanchor="bottom", xshift=4, yshift=2)
        d.layout["xaxis"] = axis(d.axis("share"), range=[0, 1])
        d.layout["yaxis"] = axis("Income per person", range=d.range([d.sweep("share", 0, 1, "y", start=True), old], [today, later], 1.12))  # fmt: skip
        d.layout["margin"] |= {"r": 20}
        near = calc("-", 0.0051, calc("size", calc("-", d.now("share"), best)))
        notes = [
            {"moved": ["share"], "text": if_positive(near, "No other share gives more income in the long run.", "")},
        ]
        if "γ" in letters:
            notes.append({"moved": ["γ"], "text": "The best share depends on how much ideas matter for output."})
        tell = [
            compared("income this year", d.now("y"), d.start("y")),
            compared("income in the long run", d.now("y*"), d.start("y*")),
        ]
        still = "Which share gives the highest income this year, and which one in the long run? Move share, and watch both points."
        sliders = d.sliders(letters, ("share",))
        for s in sliders:
            if s["letter"] == "n":  # without more people, no path of steady growth exists
                s["values"], s["least"] = [v for v in s["values"] if v > 0], 0.0001
        return d.finish(
            words("How many researchers? Income per person in ", d.place()),
            d.story([], letters, still, notes, None, tell),
            sliders,
            [*d.equation("A*"), *d.equation("y*")],
            "in the long run: the island has had this share of researchers for a long time",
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
        "Δdebt": "change of the debt ratio per year",
    }
    rows = ["Δdebt = (i − g) × debt + deficit"]
    axes = (("debt", "Δdebt"),)
    reach = {"debt": (0.0, 2.0), "deficit": (-0.04, 0.06), "i": (0.0, 0.1), "g": (0.0, 0.1)}
    graphs = {"path": "_draw_path"}
    speak = "level"
    main = "debt"
    years = 60
    when = 60

    def _draw_path(self) -> Graph:
        """The debt ratio over the years."""
        d = Drawing(self)
        falls = calc("-", d.now("g"), d.now("i"))  # how much faster income grows than interest
        rest = calc("/", d.now("deficit"), falls)
        rests = if_positive(falls, if_positive(rest, 1, 0), 0)
        first = if_positive(
            falls,
            if_positive(
                rest,
                words(
                    "Income grows faster than interest, so the debt goes to ",
                    tenth(percent(rest)),
                    " percent of GDP and rests there.",
                ),
                "Income grows faster than interest, and the government pays back, so the debt disappears. Below zero, the government has savings.",
            ),
            if_positive(
                calc("+", calc("*", calc("*", falls, -1), d.now("debt")), d.now("deficit")),
                "Interest grows as fast as income or faster, so the debt grows and never rests.",
                "Interest grows faster than income, but the government pays back enough, so the debt falls.",
            ),
        )
        still = "Move i above g. What happens to the debt?"
        end = {
            "start": calc("last", d.years(self.years, "debt", start=True)),
            "now": calc("last", d.years(self.years, "debt")),
        }
        tell = [
            goes(
                d,
                f"the debt after {self.years} years",
                tenth(percent(end["now"])),
                tenth(percent(end["start"])),
                " percent of GDP",
            )
        ]
        graph = d.path("debt", self.years, more=("i", "g", "deficit"), first=first, still=still, tell=tell)
        level_line = if_positive(rests, rest, 0)
        d.line(
            [0, self.years],
            [level_line, level_line],
            INK,
            width=1.4,
            dash="dot",
            visible=if_positive(rests, True, False),
        )
        falls = calc("-", d.now("debt", year=0), rest)
        d.note(
            0,
            level_line,
            if_positive(rests, "rest", ""),
            xanchor="left",
            xshift=9,
            yanchor=if_positive(falls, "top", "bottom"),
        )
        return graph


def debt(debt: float = 0.6, deficit: float = 0.01, i: float = 0.03, g: float = 0.05, name: str = "Islandia") -> Debt:
    """The debt of a government over the years.

    pm.debt(debt=0.6, deficit=0.01, i=0.03, g=0.05).plot()

    debt: the debt in year 0, as a share of GDP. 0.6 is 60 percent.
    deficit: spending without interest minus taxes, as a share of GDP
    i: the interest rate, such as 0.03 for 3 percent
    g: the growth rate of GDP
    """
    return fast(Debt, name, {"debt": debt, "deficit": deficit, "i": i, "g": g})
