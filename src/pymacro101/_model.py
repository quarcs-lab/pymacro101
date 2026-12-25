"""One kind of model for the whole library: numbers, equations, and the commands that every model shares.

`pm.learn.production` makes it from the lines of a student, and `pm.production` writes the same lines alone. So both
groups of functions have the same commands, the same numbers, and the same graphs.
"""

from __future__ import annotations

import copy
import html
import re
from collections.abc import Callable

import pandas as pd

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing
from pymacro101._live import Engine, Graph, said, words
from pymacro101._words import capital, clean, show, suggest


class Result:
    """What a command gives back: it shows itself as a table, and `.plot()` draws it.

    `.table` is the same table for pandas, with all decimals.
    """

    def __init__(self, title: str, table: pd.DataFrame, draw: Callable | None = None, text: str = ""):
        self.title, self.table, self.text, self._draw = title, table, text, draw

    def plot(self, *args, **options) -> Graph:
        """Draw the result as an interactive graph."""
        if self._draw is None:
            raise ValueError("This result has no graph. Use .table to see its numbers.")
        return self._draw(*args, **options)

    def _words(self) -> pd.DataFrame:
        table = self.table.map(show)
        table.index = [show(i) for i in table.index]
        return table

    def __repr__(self) -> str:
        return "\n".join(x for x in (self.title, self._words().to_string(), self.text) if x)

    def _repr_html_(self) -> str:
        below = f"<p>{html.escape(self.text)}</p>" if self.text else ""
        return f"<p><b>{html.escape(self.title)}</b></p>{self._words().to_html()}{below}"


class Maths:
    """Equations that a notebook shows as in a book. `print()` shows them as you type them."""

    def __init__(self, rows: list[tuple[str, str, str]]):
        self.rows = rows  # as text, as LaTeX, and the meaning

    def __repr__(self) -> str:
        wide = max(len(row) for row, _, _ in self.rows)
        return "\n".join(f"{row:<{wide}}   # {meaning}" if meaning else row for row, _, meaning in self.rows)

    def _repr_latex_(self) -> str:
        rows = [
            latex.replace("=", "&=", 1) + (rf" && \text{{{_safe(meaning)}}}" if meaning else "")
            for _, latex, meaning in self.rows
        ]
        return r"$\displaystyle \begin{aligned}" + r" \\[4pt] ".join(rows) + r"\end{aligned}$"


def _safe(meaning: str) -> str:
    return re.sub(r"([%$#&_{}])", r"\\\1", meaning.replace("\\", ""))


class Code:
    """A Python program as text. It looks the same with and without `print()`."""

    def __init__(self, text: str):
        self.text = text

    def __repr__(self) -> str:
        return self.text


class Check:
    """The answer of `.check()`: a few words, and a graph of both equations when they differ."""

    def __init__(self, text: str, good: bool, graph: Graph | None = None):
        self.text, self.good, self._graph = text, good, graph

    def plot(self) -> Graph:
        if self._graph is None:
            raise ValueError("Both equations are the same, so there is nothing to compare.")
        return self._graph

    def __repr__(self) -> str:
        return self.text

    def _repr_html_(self) -> str:
        rows = "".join(f"<p>{html.escape(row)}</p>" for row in self.text.splitlines())
        return rows + (self._graph._repr_html_() if self._graph else "")


class Model:
    """An economy: some numbers, and the equations that follow from them.

    Each letter of the book is a number of the model, such as `islandia.y`.
    """

    meaning: dict[str, str] = {}  # the words for each letter, when the student writes none
    graphs: dict[str, str] = {}  # the names of the key graphs, and the function that draws each one
    axes: tuple[tuple[str, str], ...] = ()  # the usual graph for each letter: ("k", "y") draws y against k
    reach: dict[str, float | tuple[float, float]] = {}  # how far a slider goes: 3 times the start, or (0, 1)
    speak = "times"  # "twice the income", or "level": "inflation is 3 instead of 2"
    only_positive = False
    parts: tuple[str, ...] = ()  # the numbers that are a part of a whole, so they stay between −1 and 1
    keywords: tuple[str, ...] = ()  # the numbers that the short form also has
    arguments: dict[str, str] = {}  # their names in the short form, when they differ
    example = ""
    hidden: tuple[str, ...] = ()
    unit = ""  # stands after the name of an axis
    time = "year"
    _before: Model | None = None
    _note = ""
    _two = False  # True when two different economies stand in one graph
    _fast: Callable | None = None

    def __init__(self, text: str, name: str):
        self.name = self.place = name
        self._read(text)

    # The numbers and the equations ----------------------------------------------------------

    def _read(self, text: str) -> None:
        self._lines = eq.read(text)
        self._numbers = {i: clean(v) for i, v in eq.numbers_of(self._lines).items()}
        # the words that a student types after # come first
        self.meaning = {x.name: x.meaning or type(self).meaning.get(x.name, "") for x in self._lines if x.name}
        self._solve()

    def _solve(self) -> None:
        found, _ = eq.solve(self._lines, self._numbers)
        self._values = {i: clean(found[i]) for i in self.meaning}

    @property
    def inputs(self) -> tuple[str, ...]:
        """The letters that you can change."""
        return tuple(self._numbers)

    def __getattr__(self, letter: str) -> float:
        # Python calls this only when it finds no other attribute with this name
        values = self.__dict__.get("_values", {})
        name = eq.GREEK.get(letter, letter)
        if name in values:
            return values[name]
        raise AttributeError(f"This model has no {letter!r}. It has: {', '.join(values)}.")

    def __getitem__(self, letter: str) -> float:
        """islandia["y"] is the same as islandia.y. It also works for a name such as "past π"."""
        return getattr(self, letter)

    def _letters(self) -> list[str]:
        return [i for i in self.meaning if i not in self.hidden]

    def _text(self) -> str:
        """The model as a student types it, with the numbers of now."""
        typed = eq.numbers_of(self._lines)
        rows = []
        for x in self._lines:
            # a number that did not change stays as the student typed it, such as 1/3
            same = x.name not in self._numbers or clean(typed[x.name]) == self._numbers[x.name]
            row = eq.text(x) if same else f"{x.name} = {self._numbers[x.name]:.12g}"
            meaning = x.meaning or self.meaning.get(x.name or "", "")
            rows.append(row + (f"   # {meaning}" if meaning else ""))
        return "\n".join(rows)

    def _number(self, letter: str, value: object) -> float:
        """Accept only a number, and explain the problem in plain words."""
        what = f"{letter} ({self.meaning[letter]})" if self.meaning.get(letter) else letter
        if isinstance(value, str):
            raise ValueError(f"{what} has to be a number without quotation marks, such as {letter}=2.")
        try:
            number = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise ValueError(f"{what} has to be a number, not {value!r}.") from None
        if not abs(number) < float("inf"):
            raise ValueError(f"{what} has to be a normal number, not {number}.")
        if self.only_positive and number <= 0:
            raise ValueError(f"{what} has to be larger than zero, not {show(number)}.")
        if letter in self.parts and not abs(number) < 1:
            raise ValueError(
                f"{what} is a part of a whole. For {show(number)} percent, write {letter}={show(number / 100)}."
            )
        return clean(number)

    # See the model -----------------------------------------------------------------------------

    def solve(self) -> Result:
        """Every number of the model, with its letter and its meaning. After a change, also the start."""
        letters, before = self._letters(), self._before
        table = pd.DataFrame({"meaning": [self.meaning.get(i, "") for i in letters]}, index=pd.Index(letters))
        text = self._note
        if before is None or set(letters) - set(before._letters()):
            table["value"] = [self[i] for i in letters]
        else:
            table["start"], table["now"] = [before[i] for i in letters], [self[i] for i in letters]
            text = self._sentence()
        return Result(self.name, table, self.plot, text)

    def _sentence(self) -> str:
        """The change in words: with 8 times the tools per person, Islandia has twice the income per person."""
        d = Drawing(self)
        main = next((y for _, y in self.axes if y in self._values and y not in self._numbers), None) or next(
            (i for i in self._values if i not in self._numbers), None
        )
        if main is None or d.other:
            return ""
        return Graph(d.engine, None, d.state, _only_story(d.story([d.outcome(main)], list(self._numbers), "", []))).text

    def equations(self) -> Maths:
        """The equations of the model, as in a book."""
        return Maths(
            [
                (eq.text(x), eq.write(x, "latex"), x.meaning or self.meaning.get(x.name or "", ""))
                for x in eq.read(self._text())
            ]
        )

    def steps(self) -> Maths:
        """Each equation, then the same equation with its numbers, then the result."""
        lines = eq.read(self._text())
        values, order = eq.solve(lines, eq.numbers_of(lines))
        said_as = {name: show(clean(value)).replace(",", "") for name, value in values.items()}
        rows = []
        for x in (x for group in order for x in group):
            answer = said_as[x.name] if x.name else ""
            both = []
            for style in ("text", "latex"):
                middle = (
                    eq.write(x.right, style, said_as)
                    if x.name
                    else f"{eq.write(x.left, style, said_as)} = {eq.write(x.right, style, said_as)}"
                )
                both.append(
                    f"{eq.write(x, style)} = {middle} = {answer}" if x.name else f"{eq.write(x, style)}:  {middle}"
                )
            rows.append((both[0], both[1], x.meaning or self.meaning.get(x.name or "", "")))
        for x in lines:
            if x.is_open:
                rows.append(
                    (f"{x.name} = {said_as[x.name]}", f"{eq.write(x.left, 'latex')} = {said_as[x.name]}", x.meaning)
                )
        return Maths(rows)

    def python(self, years: int = 50) -> Code:
        """The Python program that does the same calculation, without this library."""
        lines = eq.read(self._text())
        return Code(eq.python(lines, eq.numbers_of(lines), lambda v: f"{clean(v):.12g}", years, self._plan()))

    # Try something --------------------------------------------------------------------------------

    def change(self, *lines: str, name: str | None = None, **new: float):
        """A copy of the economy with other numbers or another equation. The first economy stays as it is.

        islandia.change(k=64)                 a number
        islandia.change("k = 64")             the same, as you write it
        islandia.change("y = A k^(1/2)")      another equation
        """
        if not lines and not new and name is None:
            raise ValueError(f"Say what changes, for example .change({next(iter(self.inputs), 'A')}=3).")
        other = copy.copy(self)
        other._before, other._note = self, ""
        changed = []
        if lines:
            rows = self._text().splitlines()
            for line in lines:
                self._replace(rows, line)
                changed += [part.strip() for part in line.partition("#")[0].split(",")]
            other._read("\n".join(rows))
        new = self._own_names(new)
        for letter in new:
            if letter not in other._numbers:
                raise ValueError(
                    f"This model has no number {letter!r} to change.{suggest(letter, other._numbers)} "
                    f"You can change: {', '.join(self.inputs)}."
                )
        if new:
            other._numbers = other._numbers | {i: other._number(i, v) for i, v in new.items()}
            other._solve()
            changed += [f"{i} = {show(v)}" for i, v in new.items()]
        other.name = name or (f"{self.place}, " + ", ".join(changed))
        other.place = name or self.place
        return other

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        """The short form writes inflation and years, and the model writes π and years of a."""
        short = {word: letter for letter, word in self.arguments.items() if letter in self._numbers}
        return {short.get(i, eq.GREEK.get(i, i)): v for i, v in numbers.items()}

    def _replace(self, rows: list[str], line: object) -> None:
        if not isinstance(line, str) or "=" not in line:
            raise ValueError('Write the change as a line, such as "k = 64", or with a letter, such as k=64.')
        for part in re.split(r"[,;](?=[^=,;]*=)", line.partition("#")[0]):
            side = " ".join(eq.GREEK.get(w, w) for w in part.partition("=")[0].split())
            here = [i for i, x in enumerate(self._lines) if x.name == side]
            if not here:
                raise ValueError(f"The model has no line for {side}. It has lines for: {', '.join(self.meaning)}.")
            meaning = line.partition("#")[2].strip() or self.meaning[side]
            rows[here[0]] = f"{part.strip()}   # {meaning}" if meaning else part.strip()

    def predict(self, *lines: str, **numbers: float) -> Graph:
        """Say first what you expect, and then see what the model finds.

        islandia.predict(k=64, y=32)          with 64 tools per person, I expect an income of 32
        islandia.predict("k = 64", "y = 32")  the same, as you write it
        """
        for line in lines:
            found = re.fullmatch(r"\s*(.+?)\s*=\s*([-−]?[\d.]+)\s*", line if isinstance(line, str) else "")
            if not found:
                raise ValueError('Write a prediction with numbers, for example .predict("k = 64", "y = 32").')
            numbers[found[1]] = float(found[2].replace("−", "-"))
        numbers = self._own_names(numbers)
        guess = {i: v for i, v in numbers.items() if i not in self._changeable()}
        new = {i: v for i, v in numbers.items() if i not in guess}
        wrong = [i for i in guess if i not in self._values]
        if wrong:
            raise ValueError(f"This model has no {wrong[0]!r}. It has: {', '.join(self._letters())}.")
        if len(guess) != 1:
            result = next((y for _, y in self.axes if y in self._values and y not in self._numbers), "y")
            first = next(iter(self.inputs), "A")
            raise ValueError(
                f"Say what changes and one result that you expect, for example .predict({first}=3, {result}=10)."
            )
        y, value = next(iter(guess.items()))
        value = Model._number(_Free(self.meaning), y, value)
        after = self.change(**new) if new else self
        x = after._across(y, list(new))
        d = after._drawing(x, y)
        found = after[y]
        right = abs(found - value) <= 0.02 * max(abs(found), 1e-9)
        first = (
            words("Your prediction is right: ", f"{y} = {said(found)}.")
            if right
            else words(f"You predicted {y} = {said(value)}. The model finds ", f"{y} = {said(found)}.")
        )
        return d.curve(x, y, guess=value, first=first)

    def _changeable(self) -> tuple[str, ...]:
        return self.inputs

    def _drawing(self, x: str, y: str, **more) -> Drawing:
        return Drawing(self, **more)

    def _across(self, y: str, changed: list[str]) -> str:
        """The letter on the horizontal axis of a graph of y."""
        d = Drawing(self)
        needs = d.needs(y)
        usual = [a for a, b in self.axes if b == y and a in needs]
        for x in (*[i for i in changed if i in usual], *usual, *[i for i in changed if i in needs], *needs):
            return x
        raise ValueError(f"No number of the model moves {y}.")

    def plot(
        self,
        graph: str | None = None,
        x: str | None = None,
        y: str | list[str] | None = None,
        sliders: list[str] | None = None,
    ) -> Graph:
        """An interactive graph with a slider for each number of the model. Move them and watch.

        graph: the name of a key graph of the model. Without a name, you get the main one.
        x and y: your own graph, for example plot(x="k", y="y"). y can also be an expression such as "s y",
            or several of them in square brackets.
        sliders: only some of the sliders, for example sliders=["A"].
        """
        made = self._plot(graph, x, y)
        if sliders is not None:
            wanted = [eq.GREEK.get(i, i) for i in ([sliders] if isinstance(sliders, str) else sliders)]
            can = [s["letter"] for s in made._picture.sliders]
            for i in wanted:
                if i not in can:
                    raise ValueError(f"This graph has no slider for {i!r}. It can have: {', '.join(can)}.")
            made._picture.sliders = [s for s in made._picture.sliders if s["letter"] in wanted]
        return made

    def _plot(self, graph: str | None, x: str | None, y: str | list[str] | None) -> Graph:
        if graph is not None and graph not in self.graphs:
            known = f" You can draw: {', '.join(self.graphs)}." if self.graphs else ' Try .plot(x="k", y="y").'
            raise ValueError(f"There is no graph {graph!r}.{suggest(graph, self.graphs)}{known}")
        if x is None and y is None and self.graphs:
            return getattr(self, self.graphs[graph or next(iter(self.graphs))])()
        if y is None:
            y = next((b for a, b in self.axes if b in self._values and (x is None or a == x)), None)
        if y is None:
            raise ValueError('Say what stands on each axis, for example .plot(x="k", y="y").')
        single = isinstance(y, str) and eq.GREEK.get(y, y) in self._values
        if x is None:
            if not single:
                raise ValueError('Say what stands on the horizontal axis, for example .plot(x="k", y=["s y", "d k"]).')
            x = self._across(eq.GREEK.get(y, y), [])
        x = eq.GREEK.get(x, x)
        if x not in self._numbers:
            raise ValueError(
                f"The horizontal axis needs one of your numbers: {', '.join(self._numbers)}. {x!r} is not one of them."
            )
        d = Drawing(self)
        if single:
            return d.curve(x, eq.GREEK.get(y, y))
        return d.curves(x, [y] if isinstance(y, str) else list(y))

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter, or many years.

        islandia.simulate(k=[1, 8, 27])         three experiments
        islandia.simulate(years=50)             fifty years, for a model with time
        islandia.simulate(years=9, e={1: 2})    a shock: e is 2 in year 1, and then it is over
        """
        values = {eq.GREEK.get(i, i): v for i, v in values.items()}
        if years is not None:
            return self._simulate_years(int(years), values)
        if len(values) != 1:
            raise ValueError(f"Choose one letter and its values, for example .simulate({self.inputs[0]}=[1, 2, 3]).")
        letter, chosen = next(iter(values.items()))
        if isinstance(chosen, (int, float, str, dict)):
            raise ValueError(f"Write the values in square brackets, for example {letter}=[1, 2, 3].")
        chosen = [float(v) for v in chosen]
        models = [self.change(**{letter: v}) for v in chosen]
        letters = [i for i in self._letters() if i != letter and len({m[i] for m in models}) > 1]
        table = pd.DataFrame({i: [m[i] for m in models] for i in letters}, index=pd.Index(chosen, name=letter))

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            y = self._column(table, y)
            before = copy.copy(self)
            before._before = None
            return before._drawing(letter, y).curve(letter, y, values=chosen)

        return Result(f"{self.place}, with several values of {letter}", table, draw)

    def _column(self, table: pd.DataFrame, y: str | None) -> str:
        usual = next((b for _, b in self.axes if b in table), table.columns[-1])
        y = eq.GREEK.get(y, y) if y else usual
        if y not in table:
            raise ValueError(f"The table has no {y!r}. You can draw: {', '.join(table.columns)}.")
        return y

    def _plan(self) -> dict:
        """Shocks that the model puts into some years by itself."""
        return {}

    def _simulate_years(self, years: int, shocks: dict[str, dict[int, float]]) -> Result:
        """Year 0 is the economy as it is. A shock such as e={1: 2} lasts only in the years that it names."""
        if not eq.moves(self._lines):
            raise ValueError(
                "This model has no time. Add an equation such as Δk = s y − d k, or use the values of one letter, "
                f"for example .simulate({self.inputs[0]}=[1, 2, 3])."
            )
        plan = self._plan()
        for letter, when_and_how in shocks.items():
            if isinstance(when_and_how, (list, tuple)):
                when_and_how = dict(enumerate(when_and_how, start=1))
            if letter not in self.inputs or not isinstance(when_and_how, dict):
                raise ValueError(
                    f"Write a shock with its years, for example {self.inputs[-1]}={{1: 2}}. You can use: {', '.join(self.inputs)}."
                )
            plan[letter] = {"years": {str(int(t)): float(v) for t, v in when_and_how.items()}, "rest": self[letter]}
        stocks = [i for i in eq.moves(self._lines) if not i.startswith("past ")]
        path = Engine(self._lines, self._numbers, plan).path(self._numbers, years)
        letters = [i for i in self._letters() if i in stocks or len({clean(v[i]) for v in path}) > 1]
        table = pd.DataFrame(
            {i: [clean(v[i]) for v in path] for i in letters}, index=pd.Index(range(years + 1), name=self.time)
        )

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            return Drawing(self, plan=plan).path(self._column(table, y), years, self.time)

        return Result(f"{self.place}, {years} {self.time}s", table, draw)

    def compare(self, *others) -> Result:
        """The numbers of several economies, side by side."""
        models = [self, *others]
        letters = [i for i in self._letters() if all(i in m._letters() for m in models)]
        table = pd.DataFrame({m.name: [m[i] for i in letters] for m in models}, index=pd.Index(letters))
        table.insert(0, "meaning", [self.meaning.get(i, "") for i in letters])
        draw = None
        if len(others) == 1 and "path" in self.graphs and type(others[0]) is type(self) and eq.moves(self._lines):
            draw = lambda: self._draw_beside(others[0])  # noqa: E731
        return Result(" and ".join(m.name for m in models), table, draw)

    def _draw_beside(self, other) -> Graph:
        """The paths of two economies in one graph. The sliders move this one."""
        me = copy.copy(self)
        me._before, me._two = other, True
        graph = me._plot("path", None, None)
        graph._picture.title = f"{self.place} and {other.place}"
        if self.speak == "times":  # "of Mainland after 60 years", and not "after 60 years of Mainland"
            story = graph._picture.story
            story["late"] = f" after {self.years} {self.time}s"
            story["outcomes"] = [o | {"words": o["words"].replace(story["late"], "")} for o in story["outcomes"]]
        return graph

    def check(self) -> Check:
        """Compare your equations with the model of the library, letter by letter."""
        if self._fast is None:
            raise ValueError("This is your own model, so the library has nothing to compare it with.")
        fast, rows, graph, good = self._fast(self._numbers), [], None, True
        theirs = {x.name: x for x in fast._lines if x.name}
        for x in self._lines:
            if x.is_number or not x.name or x.name not in fast._values:
                continue
            mine, right = self._values[x.name], fast[x.name]
            if abs(mine - right) <= 1e-9 * max(1, abs(right)):
                rows.append(f"✓ {x.name} = {show(mine)}. You and the library agree.")
                continue
            good = False
            rows += [
                f"≠ Your equation {eq.text(x)} gives {x.name} = {show(mine)}.",
                f"   The library uses {eq.text(theirs[x.name])}, which gives {x.name} = {show(right)}.",
            ]
            if graph is None:
                graph = self._both(fast, x.name)
        if not good:
            rows.append(
                "Did you want to try something new? Then compare the two curves. If not, look at your equation again."
            )
        return Check("\n".join(rows), good, graph)

    def _both(self, fast: Model, y: str) -> Graph | None:
        mine, theirs = copy.copy(self), copy.copy(fast)
        rows = [eq.text(x) for x in self._lines if x.is_number]
        for m, name in ((mine, "your equation"), (theirs, "the library")):
            m._read("\n".join(rows + [_row(x) for x in m._lines if not x.is_number and x.name]))
            m.name = m.place = name
            m._before = None
        try:
            x = mine._across(y, [])
            d = Drawing(mine, before=theirs, named=True)
            told = words(
                f"With {x} = ",
                d.now(x),
                f", your equation gives {y} = ",
                d.now(y),
                f", and the library gives {y} = ",
                d.now(y, start=["equation"]),
                ".",
            )
            made = d.curve(x, y, title=f"{capital(self.meaning.get(y) or y)}: two equations", first=told)
            made._picture.story |= {"still": "", "outcomes": [], "notes": []}
            return made
        except (ValueError, KeyError):
            return None

    def __repr__(self) -> str:
        return repr(self.solve())

    def _repr_html_(self) -> str:
        return self.solve()._repr_html_()


def _row(x: eq.Line) -> str:
    return eq.text(x) + (f"   # {x.meaning}" if x.meaning else "")


class _Free:
    """A prediction may be any number."""

    only_positive = False
    parts = ()

    def __init__(self, meaning: dict[str, str]):
        self.meaning = meaning


def _only_story(story: dict):
    from pymacro101._live import Picture

    return Picture("", [], {}, story)
