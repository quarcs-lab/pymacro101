"""Models of work: how many people search for a job, and what a person earns."""

from __future__ import annotations

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, Side, diamond
from pymacro101._live import CLOCK, Graph, calc, if_positive, level, when, words
from pymacro101._look import BLUE, GAP, INK, axis
from pymacro101._model import Check, Model, Result
from pymacro101._say import goes, tenth
from pymacro101._words import clean, show
from pymacro101.models._make import fast, plus_and_minus
from pymacro101.models.countries import RealJobs, jobs_world, real_jobs
from pymacro101.models.crosssteps import jobs_steps, labor_steps
from pymacro101.models.pathsteps import jobs_path_steps


class Jobs(Model):
    """Each month some people lose a job, and some people find one."""

    keywords = ("s", "f", "u")
    example = "Δu = s (100 − u) − f u"
    positive = ("s", "f")
    parts = ("s", "f")
    meaning = {
        "s": "share of workers who lose their job each month",
        "f": "share of the unemployed who find a job each month",
        "u": "unemployment rate",
        "Δu": "change in the unemployment rate",
        "u*": "unemployment rate at rest",
        "search": "average number of months until an unemployed person finds a job",
    }
    rows = ["Δu = s (100 − u) − f u", "u* = 100 s / (s + f)", "search = 1 / f"]
    axes = (("s", "u*"), ("f", "u*"))
    reach = {"s": (0.002, 0.04), "f": (0.02, 0.6), "u": (0.0, 30.0)}
    graphs = {"path": "_draw_path", "diagram": "_draw_diagram", "world": "_draw_world"}
    limits = {"u": (0, 100, "It is a percentage, so it goes from 0 to 100.")}
    speak = "level"
    time = "month"
    main = "u"
    years = 36
    when = "rest"

    def _draw_path(self) -> Graph:
        """The unemployment rate by month."""
        d = Drawing(self)
        rest = d.now("u*") if "u*" in d.names else d.now("u", year=1500)
        old = d.start("u*") if "u*" in d.names else d.start("u", year=1500)
        first = when("any", "", words("The unemployment rate goes to ", tenth(rest), " percent and not to zero."))
        still = words(
            "On average, an unemployed person searches for ",
            tenth(d.now("1 / f")),
            " months. Make s and f half as large. What changes for the island, and what changes for this person?",
        )
        tell = [
            goes(d, "the unemployment rate at rest", tenth(rest), tenth(old), " percent"),
            goes(d, "the average length of a search", tenth(d.now("1 / f")), tenth(d.start("1 / f")), " months"),
        ]
        if self._as_taught():
            jobs_path_steps(d, rest, old, self.years)
        graph = d.path(
            "u",
            self.years,
            "month",
            rest=rest,
            first=first,
            still=still,
            label="Unemployment rate, u (percent)",
            tell=tell,
        )
        graph._picture.equations = d.equation("u*")
        return graph

    def _draw_diagram(self) -> Graph:
        """Jobs lost and jobs found for every unemployment rate, and the way to the resting point."""
        found, lost = reversed(plus_and_minus(self, "Δu"))
        d = Drawing(self, year=0)
        letters = d.needs(lost, found)
        d.shift = [*letters, "equation"]
        rest, old_rest = (d.now("u*", **m) if "u*" in d.names else d.now("u", year=1500, **m) for m in ({}, {"start": True}))  # fmt: skip
        # 12 percent, when the month 0 of the start has 10. The scale stays while the sliders move nearby.
        high = level(
            1.2 * max(d.value_of(old_rest), d.start_numbers["u"], 1), calc("*", calc("most", rest, d.now("u")), 1.12)
        )
        d.timed = d.brief = True
        height, pairs = d.range([d.sweep("u", 0, high, i, start=True) for i in (lost, found)], [d.sweep("u", 0, high, i) for i in (lost, found)], 1.1), []  # fmt: skip
        for source, color, name in ((lost, INK, "jobs lost"), (found, BLUE, "jobs found")):
            hover = f"u = %{{x:.3~g}} percent<br>{name}: %{{y:.3~g}}"
            pairs.append(d.pair("", source, source, "u", (0, high), height[1], color, name, hover, rides=False))
        steeper = calc("-", d.now(found, at={"u": high}), d.now(lost, at={"u": high}))
        d.beside(pairs[0], calc("*", high, 0.02), None, 1, "left")
        d.beside(pairs[1], calc("*", high, 0.72), None, steeper)
        level_of = d.now(lost, at={"u": rest})
        with d.part("rest"):
            d.line([rest] * 2, [0, level_of], INK, width=1.4, dash="dot")
        with d.part("was"):
            d.old_dot(old_rest, d.start(lost, at={"u": old_rest}), (rest, level_of), symbol="square", hover=words("resting point<br>u = ", tenth(old_rest), " percent"))  # fmt: skip
        left = calc("-", rest, calc("*", high, 0.5))
        with d.part("rest"):
            d.mark(rest, level_of, hover=words("resting point<br>u = ", tenth(rest), " percent"))
            d.note(rest, 0, words("rest: u = ", tenth(rest)), yanchor="bottom", yshift=3, xanchor=if_positive(left, "right", "left"), xshift=if_positive(left, -4, 4))  # fmt: skip
        at = {"year": CLOCK}
        here, gain, loss = d.now("u", **at), d.now(lost, **at), d.now(found, **at)
        with d.part("gap"):
            d.line([here] * 2, [loss, gain], GAP, words("Δu = ", calc("-", gain, loss)), width=6)
        with d.part("point"):
            d.dot(here, loss, color=INK, hover=words("month ", CLOCK, "<br>u = ", tenth(here), " percent"))
        d.layout["xaxis"] = axis("Unemployment rate, u (percent)", range=[0, high])
        d.layout["yaxis"] = axis("Percent of the labor force, each month", range=height)
        d.time(["u"], self.years, "month", panel="2", clock=True, rest=rest, label="Unemployment rate, u (percent)")
        d.two_panels()
        d.layout["margin"] = d.layout["margin"] | {"r": 20}
        if self._as_taught():
            jobs_steps(d, lost, found, rest, old_rest)
        near = calc("-", calc("*", loss, 0.01), calc("size", calc("-", gain, loss)))
        first = words(
            "Month ", CLOCK, ": of 100 people in the labor force, ", hundredth(gain), " lose a job and ", hundredth(loss), " find one, ",
            if_positive(near, "so unemployment rests.", if_positive(calc("-", gain, loss), "so unemployment rises.", "so unemployment falls.")),
        )  # fmt: skip
        tell = [goes(d, "the unemployment rate at rest", tenth(rest), tenth(old_rest), " percent")]
        still = "Press Play. Then move u below the resting point. In which direction does unemployment go now?"
        return d.finish(
            words("Jobs lost, jobs found, and rest in ", d.place()),
            d.story([], letters, still, [], first, tell),
            d.sliders(letters),
            [*d.equation("Δu"), *d.equation("u*")],
            f"jobs lost = {lost} &nbsp; and &nbsp; jobs found = {found}",
            clock={"last": self.years, "unit": "month", "pace": 220},
        )

    def _draw_world(self, country: str = "Japan") -> Graph:
        """Unemployment, work for oneself, and income in real countries."""
        return jobs_world(country)


def hundredth(x: object) -> dict:
    return calc("/", calc("round", calc("*", x, 100)), 100)


def jobs(
    s: float = 0.01,
    f: float = 0.19,
    u: float = 10,
    name: str = "Islandia",
    country: str | None = None,
    other: str | None = None,
) -> Jobs | RealJobs:
    """Unemployment by month: pm.jobs(s=0.01, f=0.19, u=10).plot()

    pm.jobs().plot("diagram")                       why does unemployment stop above zero?
    pm.jobs().simulate(months=6)                    a table with one row for each month
    pm.jobs(country="Spain", other="Japan").plot()  real unemployment, year by year since 1991
    pm.jobs().plot("world")                         unemployment and income in many countries

    s: share of workers who lose their job each month
    f: share of the unemployed who find a job each month
    u: the unemployment rate in month 0, in percent
    country, other: Brazil, Japan, South Africa, Spain, or the United States. They come without the other numbers.
    """
    if country is not None or other is not None:
        if (s, f, u) != (0.01, 0.19, 10) or country is None:
            raise ValueError('Real countries come alone: pm.jobs(country="Spain", other="Japan").')
        return real_jobs(country, other)
    return fast(Jobs, name, {"s": s, "f": f, "u": u})


class Labor(Model):
    """Firms want people, and people want work. The wage brings both together, or it stays where it was."""

    keywords = ("demand", "supply", "floor", "c", "h")
    positive = ("demand", "c", "h")
    meaning = {
        "demand": "size of the demand",
        "supply": "size of the supply",
        "floor": "lowest wage",
        "c": "jobs lost when the wage rises by 1",
        "h": "extra workers when the wage rises by 1",
        "market wage": "wage that brings demand and supply together",
        "w": "wage",
        "L": "number of people with a job",
        "without a job": "people who want a job at this wage and find none",
    }
    rows = [
        "market wage = (demand − supply) / (c + h)",
        "w = max(market wage, floor)",
        "L = max(0, demand − c w)",
        "without a job = supply + h w − L",
    ]
    axes = (("demand", "w"),)
    reach = {"demand": (110.0, 290.0), "supply": (0.0, 80.0), "floor": (0.0, 10.0)}
    graphs = {"market": "_draw_market"}
    speak = "level"

    def _market(self, d: Drawing | Side, top: dict, wide: dict) -> dict:
        """Demand and supply for work, with the wage on the vertical axis. It returns the people without a job."""
        gap = d.now("without a job")
        some = calc("-", gap, 0.01)  # positive when people find no job
        for source, color, name in (
            ("demand − c × height", BLUE, "demand"),
            ("supply + h × height", INK, "supply"),
        ):
            hover = f"{name}<br>people: %{{x:.4~g}}<br>wage: %{{y:.3~g}}"
            # the point is not on both lines when the lowest wage stops the market, so the words speak of the line only
            pair = d.pair(source, source, "height", (0, top), wide, color, name, hover, turned=True, rides=False)
            at = calc("*", top, 0.12 if name == "demand" else 0.93)
            d.beside(pair, at)
        low = d.now("floor")
        there = when(["floor"], if_positive(d.start("floor"), True, False), False)
        old = d.old([0, wide], [d.start("floor")] * 2, [low] * 2, GAP, words("lowest wage: ", d.start("floor")), width=1.8, visible=there)  # fmt: skip
        d.old_name(old, calc("*", wide, 0.99), d.start("floor"), words("lowest wage ", d.word), GAP, xanchor="right", yanchor="bottom")  # fmt: skip
        d.line(
            [0, wide],
            [low, low],
            GAP,
            words("lowest wage: ", low),
            width=1.6,
            dash="dot",
            visible=if_positive(low, True, False),
        )
        d.note(
            calc("*", wide, 0.99),
            low,
            if_positive(low, "lowest wage", ""),
            GAP,
            xanchor="right",
            yanchor="top",
            yshift=-2,
        )
        with d.part("gap"):
            d.line(
                [d.now("L"), calc("+", d.now("L"), gap)],
                [d.now("w")] * 2,
                GAP,
                words("without a job: ", gap),
                width=7,
                visible=if_positive(some, True, False),
            )
            d.note(
                calc("+", d.now("L"), calc("*", gap, 0.5)),
                d.now("w"),
                if_positive(some, words("without a job: ", gap), ""),
                GAP,
                yanchor="bottom",
                yshift=8,
            )
        with d.part("was"):
            d.was((d.start("L"), d.start("w")), (d.now("L"), d.now("w")), (wide, top), color=INK)
        with d.part("point"):
            d.dot(
                d.now("L"),
                d.now("w"),
                hover=words("w = ", d.now("w"), "<br>L = ", d.now("L")),
            )
            # between the two lines on the right, or below the lowest wage when people find no job
            d.note(
                d.now("L"),
                d.now("w"),
                words("w = ", d.now("w")),
                INK,
                xanchor=if_positive(some, "right", "left"),
                xshift=if_positive(some, -8, 13),
                yanchor=if_positive(some, "top", "middle"),
                yshift=if_positive(some, -6, 0),
            )
        return gap

    def _draw_market(self) -> Graph:
        """Demand and supply for work, with the wage on the vertical axis."""
        d = Drawing(self)
        d.shift = ["demand", "supply", "floor"]
        top, wide = _room([d])
        gap = self._market(Side(d, "", {}), top, wide)
        labor_steps(d)
        some = calc("-", gap, 0.01)
        d.layout["xaxis"] = axis("People, L", range=[0, wide])
        d.layout["yaxis"] = axis("Wage, w", range=[0, top])
        d.layout["margin"] = d.layout["margin"] | {"r": 24}
        letters = [*d.shift, "c", "h"]
        tell = [
            goes(d, "the wage", d.now("w"), d.start("w")),
            goes(d, "the number of people with a job", calc("round", d.now("L")), calc("round", d.start("L"))),
        ]
        nobody = "Everybody who wants a job at this wage has one."
        notes = [
            {
                "moved": letters,
                "text": if_positive(
                    some, words("At this wage, ", calc("round", gap), " more people want a job and find none."), nobody
                ),
            }
        ]
        still = if_positive(
            d.now("floor"),
            "Firms need fewer people: move demand to the left. The wage cannot fall below the dotted line. Who loses?",
            "Firms need fewer people: move demand to the left. Then set the lowest wage, floor, to the wage of the start. Who wins, and who loses?",
        )
        story = d.story([], letters, still, notes, tell=tell)
        lines = [f"L = demand − {show(d.now_numbers['c'])} w", f"L = supply + {show(d.now_numbers['h'])} w"]
        title = words("The market for labor in ", d.place())
        return d.finish(
            title, story, d.sliders(d.shift), [], f"demand: {lines[0]} &nbsp; and &nbsp; supply: {lines[1]}"
        )

    def compare(self, *others) -> Result:
        """Several markets side by side. Two of them also have a graph: `.compare(other).plot()`."""
        others = tuple(o._library() if isinstance(o, TypedLabor) else o for o in others)
        result = super().compare(*others)
        if len(others) == 1 and isinstance(others[0], Labor):
            result._draw = lambda: self._draw_two(others[0])
        return result

    def _draw_two(self, other: Labor) -> Graph:
        """Two markets beside each other. A slider moves both of them in the same way."""
        d = Drawing(self)
        letters = [i for i in ("demand", "supply", "floor", "c", "h") if self[i] != other[i]]
        sides = [Side(d, panel, {i: m[i] for i in letters}) for panel, m in (("", self), ("2", other))]
        d.shift = [i for i in ("demand", "supply", "floor") if i not in letters]
        top, wide = _room(sides)
        told = []
        for side, m, panel in zip(sides, (self, other), ("", "2")):
            gap = self._market(side, top, wide)
            some = calc("-", gap, 0.01)
            d.layout["xaxis" + panel] = axis("People, L", range=[0, wide], anchor="y" + panel)
            d.layout["yaxis" + panel] = axis("Wage, w", range=[0, top], anchor="x" + panel)
            d.layout["annotations"].append({"x": 0.5, "y": 1, "xref": f"x{panel} domain", "yref": f"y{panel} domain", "text": f"<b>{m.place}</b>", "showarrow": False, "yanchor": "bottom", "yshift": 4})  # fmt: skip
            told.append(words(f"{m.place}: the wage is ", side.now("w"), ", and ", calc("round", side.now("L")), " people have a job", if_positive(some, words(". ", calc("round", gap), " more want a job at this wage and find none."), ".")))  # fmt: skip
        d.two_panels()
        d.layout["margin"] |= {"r": 20, "t": 30}
        still = "Move demand further to the left. On which side do more people lose their job, and on which side does everybody with a job earn less?"
        story = d.story([], d.shift, still if "demand" in d.shift else "", [], words(told[0], " ", told[1]))
        return d.finish("Two markets for labor", story, d.sliders(d.shift), [], "")

    def _predicted(self, y, guess, first):
        if y not in ("w", "L"):
            return None
        graph = self._draw_market()
        graph._picture.story |= {"first": first, "still": "", "tell": [], "notes": []}
        if guess is not None:
            d = Drawing(self)
            at = (d.now("L"), guess) if y == "w" else (guess, d.now("w"))
            graph._picture.data.append(diamond(*at, y, guess))
        return graph


def _room(sides: list) -> tuple[dict, dict]:
    """The ends of both axes. They hold every place of the sliders, so two pictures of a market have the same scale."""
    high = right = 0
    for d in sides:
        high = calc("most", high, calc("most", d.now("w"), d.now("floor")))
        right = calc("most", right, calc("most", calc("+", d.now("L"), d.now("without a job")), d.now("demand")))
    d = sides[0]
    return (
        level(1.9 * max(d.value_of(i.start("w")) for i in sides), calc("*", high, 1.15)),
        level(1.5 * max(d.value_of(i.start("demand")) for i in sides), calc("*", right, 1.02)),
    )


def labor(
    demand: float = 200, supply: float = 20, floor: float = 0, c: float = 20, h: float = 10, name: str = "Islandia"
) -> Labor:
    """The market for labor: pm.labor().plot()

    pm.labor().change(demand=170).plot()     demand falls, and the wage falls too
    pm.labor(floor=6).change(demand=170)     demand falls, and the wage cannot fall

    demand: size of the demand, in L = demand − c w
    supply: size of the supply, in L = supply + h w
    floor: the lowest wage. 0 means that the wage can move freely.
    c: the jobs that firms cut when the wage rises by 1
    h: the extra people who want to work when the wage rises by 1
    """
    made = fast(Labor, name, {"demand": demand, "supply": supply, "floor": floor, "c": c, "h": h})
    wage = max(made["market wage"], 1)
    made.reach = {
        "demand": (0.55 * made["demand"], 1.45 * made["demand"]),
        "supply": (
            min(max(made["supply"] - 0.3 * made["demand"], 0), made["supply"]),
            made["supply"] + 0.3 * made["demand"],
        ),
        "floor": (0.0, 1.6 * wage),
    }
    return made


class TypedLabor(Model):
    """The market for labor, written by a student: two lines for L, and the wage that makes both true."""

    example = "L = 200 − 20 w"
    meaning = {
        "w": "wage",
        "L": "number of people with a job",
        "without a job": "people who want a job at this wage and find none",
    }
    speak = "level"
    graphs = {"market": "_draw_market"}
    needs = (
        "The market needs two lines: the people whom firms want, such as L = 200 - 20 w, and the people who want to "
        "work, such as L = 20 + 10 w. The line w = ? asks for the wage that makes both true."
    )

    def _sides(self) -> list[tuple[int, float, float]]:
        """The lines for L: the place of each line, L at a wage of 0, and the change of L when the wage rises by 1."""
        found = []
        for n, x in enumerate(self._lines):
            if x.right is not None and isinstance(x.left, eq.Name) and x.left.name == "L" and not x.is_number:
                found.append((n, *self._straight(x.right)))
        return found

    def _straight(self, tree: object, **more: float) -> tuple[float, float]:
        values = self._numbers | more
        try:
            at = [eq.calculate(tree, values | {"w": w}) for w in (0.0, 1.0, 7.0)]
        except KeyError as letter:
            raise ValueError(f"This line needs a number for {letter.args[0]}.") from None
        if abs(at[2] - at[0] - 7 * (at[1] - at[0])) > 1e-9 * max(1, *map(abs, at)):
            raise ValueError("This graph needs straight lines, such as L = 200 - 20 w.")
        return at[0], at[1] - at[0]

    def _library(self) -> Labor:
        """The same market as pm.labor. Its numbers come from the lines of the student."""
        sides = [(a, b) for _, a, b in self._sides()]
        want = next((s for s in sides if s[1] < 0), None)
        work = next((s for s in sides if s[1] > 0), None)
        rest = next((x for x in self._lines if x.name == "without a job" and x.right is not None), None)
        if work is None and rest is not None:  # without a job = 20 + 10 w − L
            work = self._straight(rest.right, L=0.0)
        if len(sides) == 2 and (want is None or work is None):
            raise ValueError("Both lines go in the same direction. When the wage rises, firms want fewer people, and more people want to work.")  # fmt: skip
        if want is None or work is None or work[1] <= 0:
            raise ValueError(self.needs)
        fixed = self._numbers.get("w", self._numbers.get("floor", 0.0))
        numbers = {"demand": want[0], "supply": work[0], "floor": fixed, "c": -want[1], "h": work[1]}
        made = labor(**{i: clean(v) for i, v in numbers.items()}, name=self.name)
        made.place = self.place
        return made

    def _draw_market(self) -> Graph:
        """The same graph as pm.labor().plot()."""
        made = self._library()
        if self._before is not None:
            made._before = self._before._library()
        return made._draw_market()

    def _replace(self, rows: list[str], line: object) -> None:
        """Both sides of the market begin with L, so the direction of the new line says which one it replaces."""
        text = line.partition("#")[0] if isinstance(line, str) else ""
        if text.partition("=")[0].strip() != "L" or len(self._sides()) != 2:
            return super()._replace(rows, line)
        known = [f"{i} = 1" for i in self._numbers if i != "w"]  # a line can only use letters that the model has
        _, slope = self._straight(eq.read("\n".join([*known, "w = ?", text]))[-1].right)
        same = [n for n, _, b in self._sides() if b * slope > 0]
        if len(same) != 1:
            raise ValueError("Write a line that falls or rises with the wage, such as L = 170 - 20 w.")
        meaning = line.partition("#")[2].strip() or self._lines[same[0]].meaning
        rows[same[0]] = f"{text.strip()}   # {meaning}" if meaning else text.strip()

    def compare(self, *others) -> Result:
        """Several markets side by side, also with pm.labor()."""
        return self._library().compare(*others)

    def change(self, *lines: str, name: str | None = None, **new: float) -> TypedLabor:
        for i in new:
            if i in ("demand", "supply") and i not in self._numbers:
                line = "L = 170 - 20 w" if i == "demand" else "L = 35 + 10 w"
                raise ValueError(f'You typed this market yourself, so write the new line: .change("{line}").')
        return super().change(*lines, name=name, **new)

    def predict(self, *_lines, **_numbers):
        raise ValueError("A prediction needs the short form: pm.labor().predict(demand=170, w=4).")

    def check(self) -> Check:
        """Do the two lines describe a market, and does your wage fit both of them?"""
        made = self._library()
        w, people = made["w"], made["L"]
        if self["w"] < -1e-9:
            crosses = "" if "w" in self._numbers else f" Both lines cross at a wage of {show(self['w'])}, so this market has no equilibrium. Even at a wage of 0, more people want to work than firms need."  # fmt: skip
            return Check(f"≠ A wage cannot be below zero.{crosses}", False, made.plot())
        if self["L"] < -1e-9:
            left = made["without a job"]
            nobody = f"nobody has a job, and {show(left)} people want one and find none" if left > 1e-9 else "nobody has a job, and nobody wants one"  # fmt: skip
            return Check(f"≠ At a wage of {show(self['w'])}, your line gives L = {show(self['L'])}. A number of people cannot be below zero. No firm pays this wage, so {nobody}.", False, made.plot())  # fmt: skip
        if abs(self["w"] - w) > 1e-7 * max(1, w):
            return Check(f"≠ At a wage of {show(self['w'])}, firms want more people than they can find, so the wage rises to {show(w)}.", False, made.plot())  # fmt: skip
        rows = [
            f"✓ When the wage rises by 1, firms want {show(made['c'])} fewer people, and {show(made['h'])} more people want to work.",
            f"✓ w = {show(w)} and L = {show(people)}. The library finds the same numbers.",
        ]
        if made["without a job"] > 1e-9:
            rows.append(f"   At this wage, {show(made['without a job'])} people want a job and find none.")
        return Check("\n".join(rows), True)
