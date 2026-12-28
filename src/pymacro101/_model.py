"""One kind of model for the whole library: numbers, equations, and the commands that every model shares.

`pm.learn.production` makes it from the lines of a student, and `pm.production` writes the same lines alone. So both
groups of functions have the same commands, the same numbers, and the same graphs.
"""

from __future__ import annotations

import copy
import html
import inspect
import re
from collections.abc import Callable

import numpy as np
import pandas as pd

from pymacro101 import _equations as eq
from pymacro101._draw import Drawing, diamond
from pymacro101._live import Engine, Graph, calc, if_positive, labels, said, words
from pymacro101._look import BLUE, GUESS, axis
from pymacro101._table import Table
from pymacro101._words import capital, clean, show, suggest, typed


class Result:
    """What a command gives back. A notebook shows it as a table.

    result.table()      the table, and .table("y", every=10) shows only some columns and rows
    result.plot()       the graph
    result.data         the numbers for pandas, with all decimals: result.data["y"]
    """

    def __init__(
        self,
        title: str,
        data: pd.DataFrame,
        draw: Callable | None = None,
        text: str = "",
        meaning: dict[str, str] | None = None,
        main: str | None = None,
        note: str = "",
    ):
        self.title, self.data, self.text, self._draw = title, data, text, draw
        self._more = {"meaning": meaning, "main": main, "note": note}

    def plot(self, *args, **options) -> Graph:
        """Draw the result as an interactive graph.

        island.simulate(years=50).plot("k")     one column of the table over the years. Without a letter: the main one
        island.simulate(k=[1, 8]).plot("y")     the same for several values of one letter
        one.compare(two).plot()                 two economies in one graph
        one.compare(two, three).plot("y")       three economies or more: bars of one letter

        `steps`, `guide`, `sliders`, and names of graphs belong to the graphs of a model, such as
        island.change(s=0.3).plot(steps=True).
        """
        if self._draw is None:
            raise ValueError("This result has no graph. Use .table() to see its numbers.")
        try:
            inspect.signature(self._draw).bind(*args, **options)
        except TypeError:
            takes = inspect.signature(self._draw).parameters
            told = "Here, .plot() takes one letter of the table, such as .plot(\"y\")." if takes else "Here, .plot() takes nothing in its parentheses."  # fmt: skip
            raise ValueError(told + " Steps, sliders, and names of graphs belong to a model, such as pm.saving().change(s=0.3).plot(steps=True).") from None  # fmt: skip
        return self._draw(*args, **options)

    def __getattr__(self, word: str):
        if word.startswith("_"):
            raise AttributeError(word)
        raise no_such_command("result", word, ["plot", "table"], [])

    def table(self, *columns: str, every: int | None = None) -> Table:
        """The numbers as a table. A long table shows only some of its years.

        columns: only some of the letters, for example .table("k", "y"). Without letters, you get all of them.
        every: .table(every=10) shows every tenth year, and .table(every=1) shows all of them. Without it, a table of
            more than 12 rows chooses a step by itself, and says it below. It works for years and other rows that
            count, and does nothing in a table with one row for each letter.
        """
        data = self.data
        if columns:
            wanted = [eq.GREEK.get(i, i) for i in columns]
            here = list(data.index) if "meaning" in data else list(data.columns)
            for i in wanted:
                if i not in here:
                    raise ValueError(f"The table has no {i!r}.{suggest(i, here)} It has: {', '.join(here)}.")
            data = data.loc[wanted] if "meaning" in data else data[wanted]
        return Table(self.title, data, self.text, every=every, **self._more)

    def __repr__(self) -> str:
        return repr(self.table())

    def _repr_html_(self) -> str:
        return self.table()._repr_html_()


def whole_number(years: object, time: str = "year") -> int:
    """The number of years of a graph or a table."""
    good = isinstance(years, (int, float, np.integer, np.floating)) and years == years and 1 <= years <= 2000
    if not good or int(years) != years:
        raise ValueError(f"{time}s= needs a whole number from 1 to 2,000, such as {time}s=10, not {years!r}.")
    return int(years)


def no_such_command(kind: str, word: str, commands: list[str], letters: list[str]) -> AttributeError:
    """The answer to a mistyped command, such as .plott(). It is short when the library can guess the right word."""
    told = f"This {kind} has no {word!r}."
    if hint := suggest(word, [*commands, *letters]):
        return AttributeError(told + hint)
    told += f" Its commands are {', '.join(f'.{c}()' for c in commands)}."
    return AttributeError(told + (f" Its letters are {', '.join(letters)}." if letters else ""))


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


COMMANDS = ["plot", "table", "predict", "change", "compare", "simulate", "steps", "equations", "check", "python"]


class Model:
    """An economy: some numbers, and the equations that follow from them.

    Each letter of the book is a number of the model, such as `islandia.y`.
    """

    meaning: dict[str, str] = {}  # the words for each letter, when the student writes none
    graphs: dict[str, str] = {}  # the names of the key graphs, and the function that draws each one
    axes: tuple[tuple[str, str], ...] = ()  # the usual graph for each letter: ("k", "y") draws y against k
    reach: dict[str, float | tuple[float, float]] = {}  # how far a slider goes: 3 times the start, or (0, 1)
    speak = "times"  # "twice the income", or "level": "inflation is 3 instead of 2"
    rows: list[str] = []  # the equations of the short form
    only_positive = False
    positive: tuple[str, ...] = ()  # these numbers have to be larger than zero
    parts: tuple[str, ...] = ()  # the numbers that are a part of a whole, so they stay between −1 and 1
    limits: dict[str, tuple] = {}  # the lowest and the highest value of a letter, and the reason
    whole: tuple[str, ...] = ()  # numbers without decimals, such as a number of years
    dates: tuple[str, ...] = ()  # numbers that are a year, so they are written as 2007 and not as 2,007
    switches: dict[str, tuple[str, str]] = {}  # letters that are 0 or 1, and the words for both
    waits: dict[str, str] = {}  # a slider that does nothing while another letter is zero
    worlds: tuple[str, ...] = ("world",)  # the graphs that show one country among many others
    keywords: tuple[str, ...] = ()  # the numbers that the short form also has
    arguments: dict[str, str] = {}  # their names in the short form, when they differ
    also: dict[str, str] = {}  # other names that the short form accepts
    example = ""
    hidden: tuple[str, ...] = ()
    columns: tuple[str, ...] = ()  # results that a table over the years always shows, also when they stand still
    main = ""  # the result that a table over the years marks, and that its graph draws
    shape = "curve"  # what the words call the graph of one letter against another one
    unit = ""  # stands after the name of an axis
    time = "year"
    years = 50  # how far a graph over time goes
    no_steps = "This graph has no steps. Leave out steps=True, and move the sliders."
    no_guide = "This graph has no guide. Leave out guide=True, and move the sliders."
    guides: dict[str, str] = {}  # for each graph with a guide: what to write when the numbers do not fit its story
    when: int | str | None = None  # the usual moment of a prediction: a year, "rest", or this year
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
        self._numbers = {i: self._number(i, v) for i, v in self._numbers.items()}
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
        if name not in values:
            name = type(self).also.get(name, name)
        if name in values:
            return values[name]
        if letter.startswith("_"):
            raise AttributeError(letter)
        raise no_such_command("model", letter, COMMANDS, [i for i in values if i not in self.hidden and i != "me"])

    def __getitem__(self, letter: str) -> float:
        """islandia["y"] is the same as islandia.y. It also works for a name such as "past π"."""
        return getattr(self, letter)

    def _letters(self) -> list[str]:
        return [i for i in self.meaning if i not in self.hidden]

    def _as_taught(self) -> bool:
        """True when the model has the equations of its class, now and before, so that ready explanations are true for it."""

        def found(lines: list) -> set[tuple[str, str]]:
            return {(x.name, eq.text(x.right)) for x in lines if x.name and x.right is not None and not x.is_number}

        try:
            taught = found(eq.read("\n".join([*(f"{i} = 1" for i in self._numbers if not any(row.startswith(f"{i} =") for row in self.rows)), *self.rows])))
        except (eq.EquationError, AttributeError):  # the student has other letters
            return False
        return all(found(m._lines) == taught for m in (self, self._before) if m is not None)

    def _text(self) -> str:
        """The model as a student types it, with the numbers of now."""
        first = eq.numbers_of(self._lines)
        rows = []
        for x in self._lines:
            # a number that did not change stays as the student typed it, such as 1/3
            same = x.name not in self._numbers or clean(first[x.name]) == self._numbers[x.name]
            row = eq.text(x) if same else f"{x.name} = {typed(self._numbers[x.name])}"
            meaning = x.meaning or self.meaning.get(x.name or "", "")
            rows.append(row + (f"   # {meaning}" if meaning else ""))
        return "\n".join(rows)

    def share_limit(self, letter: str) -> float | None:
        """A typed letter such as `share` is a part of a whole, so it stays between 0 and 1. When the model has no
        answer at 1, as in 1 / (1 - share), it stops a little earlier."""
        if type(self) is not Model or letter.split(" ")[0] != "share":
            return None
        start = (self._before or self)._numbers.get(letter)
        if start is None or not 0 <= start < 1:  # 60 is a share in percent
            return None
        try:
            found = eq.solve(self._lines, self._numbers | {letter: 1.0})[0]
        except (ValueError, ZeroDivisionError):
            return 0.95
        return 1.0 if all(abs(v) < 1e9 for v in found.values()) else 0.95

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
        if (self.only_positive or letter in getattr(self, "positive", ())) and number <= 0:
            raise ValueError(f"{what} has to be larger than zero, not {show(number)}.")
        if letter in self.parts and not abs(number) < 1:
            raise ValueError(
                f"{what} is a part of a whole. For {show(number)} percent, write {letter}={show(number / 100)}."
            )
        limit = getattr(self, "share_limit", lambda _: None)(letter) if getattr(self, "_lines", None) else None
        if limit and not 0 <= number <= limit:
            why = "" if limit == 1 else " Close to 1, this model has no answer any more."
            raise ValueError(f"{what} is a part of a whole, so it goes from 0 to {show(limit)}.{why}")
        if letter in self.switches and number not in (0, 1):
            raise ValueError(f"{what} is a switch, so it is True or False.")
        if letter in getattr(self, "whole", ()) and not number.is_integer():
            raise ValueError(f"{what} has to be a whole number, not {show(number)}.")
        if letter in self.limits:
            low, high, why = self.limits[letter]
            if (low is not None and number < low) or (high is not None and number > high):
                raise ValueError(f"{what} cannot be {show(number)}. {why}")
        return clean(number)

    # See the model -----------------------------------------------------------------------------

    def solve(self) -> Result:
        """Every number of the model, with its letter and its meaning. After a change, also the start."""
        letters, before, note = self._letters(), self._before, ""
        table = pd.DataFrame({"meaning": [self.meaning.get(i, "") for i in letters]}, index=pd.Index(letters))
        text = self._note
        if before is None or set(letters) - set(before._letters()):
            (own,), note = self._shown([self])
            table["value"] = [own[i] for i in letters]
        else:
            (start, now), note = self._shown([before, self])
            table["start"], table["now"] = [start[i] for i in letters], [now[i] for i in letters]
            text = self._main_sentence() or self._sentence()
        return Result(self.name, table, self.plot, text, note=note)

    def _shown(self, models: list) -> tuple[list, str]:
        """The numbers of several economies in one table, and a note about them."""
        return models, ""

    def _same_tools(self, *letters: str) -> str:
        """A note for numbers of one year in which the tools stay as they are, in a model where they change over the years."""
        return ""

    def _main_sentence(self) -> str:
        """A model with time, or with rates in percent, says what the change means, as its main graph does."""
        if not self.graphs or (self.speak != "level" and not eq.moves(self._lines)):
            return ""
        try:
            return self.plot().text
        except ValueError:  # an equation of the student that the graph cannot draw
            return ""

    def _sentence(self) -> str:
        """The change in words: with 8 times the tools per person, Islandia has twice the income per person."""
        d = Drawing(self)
        results = [i for i in self._values if i not in self._numbers]
        if not self.keywords:
            results.reverse()  # the own model of a student ends with the result that it is about
        main = next((y for _, y in self.axes if y in results), None) or next(iter(results), None)
        if main is None or d.other:
            return ""
        return Graph(d.engine, None, d.state, _only_story(d.story([d.outcome(main)], list(self._numbers), "", []))).text

    def table(self, *letters: str, years: int | None = None, every: int | None = None, **values) -> Table:
        """The numbers of the model as a table. The graph is `.plot()`.

        islandia.table()                    every number, with its letter and its meaning
        islandia.table(k=[1, 8, 27])        three experiments, one in each row
        islandia.table(years=50)            fifty years, for a model with time
        islandia.table("y", years=50, every=10)     only income, and only every tenth year
        islandia.table(years=9, s={1: 0.3})         a shock: s is 0.3 in year 1, and then it is over
        islandia.change(s=0.3).table()              the start and now, side by side

        letters: only some of the letters. Without them, you get all.
        years: how many years. A model that counts months, such as pm.jobs(), also takes months.
        every: every=10 shows every tenth year, and every=1 all of them. Without it, a long table chooses a step.
        values: one letter with several values in square brackets, or, with years, the years of a shock.
        """
        result = self.solve() if years is None and not values else self.simulate(years, **values)
        return result.table(*letters, every=every)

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
                if style == "text":
                    middle, answer = middle.replace("-", "−"), answer.replace("-", "−")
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

    def python(self, years: int | None = None, **months) -> Code:
        """The Python program that does the same calculation, without this library.

        years: the final year, as in simulate(years=5). A model that counts months also takes months.
        The final stocks and outputs all belong to that period. Simultaneous equations need SciPy as well as NumPy;
        both are available in Google Colab. The program checks that the equations were solved successfully.
        """
        years = self._how_long(years, months)
        if months:
            raise TypeError(f"python() needs only the number of {self.time}s, such as python({self.time}s=50).")
        years = 50 if years is None else whole_number(years, self.time)
        lines = eq.read(self._text())
        numbers = eq.numbers_of(lines)
        plan = {i: p | {"rest": numbers.get(p.get("rest"), p.get("rest"))} for i, p in self._plan().items()}
        return Code(eq.python(lines, numbers, typed, years, plan, self.time))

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
                    f"This model has no number {letter!r} to change.{suggest(letter, self._keyword_names())} "
                    f"You can change: {self._keywords_said()}."
                )
        if new:
            other._numbers = other._numbers | {i: other._number(i, v) for i, v in new.items()}
            other._solve()
            changed += [f"{i} = {str(v) if i in self.dates else show(v)}" for i, v in new.items()]
        if other._numbers.keys() != self._numbers.keys():  # an equation became a number, or a number an equation
            first = copy.copy(other)  # so the graph starts after this step, and shows what the other numbers do
            first._numbers = {i: self._numbers.get(i, v) for i, v in other._numbers.items()}
            if first._numbers != other._numbers:
                first._before, first.name = self, self.name
                try:
                    first._solve()
                    other._before = first
                except ValueError:  # the new line has no answer with the old numbers
                    pass
        other.name = name or (f"{self.place}, " + ", ".join(changed))
        other.place = name or self.place
        return other

    def _own_names(self, numbers: dict[str, object]) -> dict[str, object]:
        """The short form writes inflation and years, and the model writes π and years of a."""
        short = {word: letter for letter, word in self.arguments.items() if letter in self._numbers}
        short |= {word: letter for word, letter in self.also.items() if letter in self._numbers}
        short |= {letter.replace(" ", "_"): letter for letter in (*self._values, *self._numbers) if " " in letter}
        return {short.get(eq.GREEK.get(i, i), eq.GREEK.get(i, i)): v for i, v in numbers.items()}

    def _keyword(self, letter: str) -> str:
        """What a student types before the equal sign: foreign for foreign i, and years for years of a."""
        return self.arguments.get(letter, letter.replace(" ", "_"))

    def _keyword_names(self) -> list[str]:
        return [self._keyword(i) for i in self.inputs]

    def _keywords_said(self) -> str:
        """a, b, and foreign (for foreign i)"""
        return ", ".join(k if k == i else f"{k} (for {i})" for i, k in zip(self.inputs, self._keyword_names()))

    def _replace(self, rows: list[str], line: object) -> None:
        if not isinstance(line, str) or "=" not in line:
            raise ValueError('Write the change as a line, such as "k = 64", or with a letter, such as k=64.')
        for part in re.split(r"[,;](?=[^=,;]*=)", line.partition("#")[0]):
            side = " ".join(eq.GREEK.get(w, w) for w in part.partition("=")[0].split())
            if side in self.also and side not in self._values and self.also[side] in self._values:
                side = self.also[side]
                part = f"{side} = {part.partition('=')[2]}"
            here = [i for i, x in enumerate(self._lines) if x.name == side]
            if not here:
                raise ValueError(f"The model has no line for {side}. It has lines for: {', '.join(self.meaning)}.")
            meaning = line.partition("#")[2].strip() or self.meaning[side]
            rows[here[0]] = f"{part.strip()}   # {meaning}" if meaning else part.strip()

    def predict(self, *lines: str, after: int | str | None = None, **numbers: float | str) -> Graph:
        """Say first what you expect, and then see what the model finds.

        islandia.predict(k=64, y=32)              with 64 tools per person, I expect an income of 32
        islandia.predict(k=64, y="up")            only a direction: "up", "down", or "same"
        islandia.predict("k = 64", "y = 32")      the same, as you write it
        island.predict(s=0.3, y=5, after=20)      in a model with time: after 20 years
        island.predict(s=0.3, y=5, after="rest")  or when nothing changes any more
        """
        for line in lines:
            found = re.fullmatch(
                r"\s*(.+?)\s*(?:=|\bgoes\b|\bstays\b)\s*(.+?)\s*", line if isinstance(line, str) else ""
            )
            if not found:
                raise ValueError(
                    'Write a prediction as a line with =, for example .predict("k = 64", "y = 32") or .predict("k = 64", "y = up").'
                )
            numbers[found[1]] = _guess(found[2])
        for i in ("year", "when", "month", "at", "in"):
            if i in numbers and i not in self._values:
                raise ValueError(f"Write the moment of a prediction with after=, for example after={show(numbers[i])}.")
        if after is None and self.time + "s" in numbers and self.time + "s" not in self.arguments.values():
            after = numbers.pop(self.time + "s")
        numbers = self._own_names(numbers)
        guess = {i: v for i, v in numbers.items() if i not in self._changeable()}
        if not guess:  # u and debt are numbers of the start and also results, so the last one is the prediction
            stocks = [i for i in numbers if i in eq.moves(self._lines)]
            guess = {stocks[-1]: numbers[stocks[-1]]} if stocks else {}
        new = {i: v for i, v in numbers.items() if i not in guess}
        wrong = [i for i in guess if i not in self._values]
        if wrong:
            raise ValueError(f"This model has no {wrong[0]!r}. It has: {', '.join(self._letters())}.")
        if len(guess) != 1:
            result = next((y for _, y in self.axes if y in self._values and y not in self._numbers), "y")
            first = next(iter(self.inputs), "A")
            raise ValueError(
                f"Say what changes and one result that you expect, for example .predict({first}=3, {result}=10) "
                f'or .predict({first}=3, {result}="up").'
            )
        y, value = next(iter(guess.items()))
        if isinstance(value, str) and value.lower() in DIRECTIONS:
            value = DIRECTIONS[value.lower()]
        elif isinstance(value, str):
            raise ValueError(f'Predict {y} with a number, or with one of the words "up", "down", and "same".')
        else:
            value = Model._number(_Free(self.meaning), y, value)
        then = self.change(**new) if new else self
        year, when_words = then._moment(y, after)
        d = Drawing(then, plan=then._plan()) if year is not None else then._drawing(then._across(y, list(new)), y)
        first = words(_verdict(d, y, value, year, when_words), then._doubt(d, y, year))
        number = None if isinstance(value, str) else value
        special = then._predicted(y, number, first)
        if special is not None:
            return special
        if year is None:
            return d.curve(then._across(y, list(new)), y, guess=number, first=first)
        last = then.years if year > 1000 else max(year, min(then.years, 2 * year if year > 1 else then.years))
        graph = d.path(y, last, self.time, first=first, still="", also=[number] if number is not None else [])
        graph._picture.story |= {"outcomes": [], "notes": []}
        if number is not None:
            d.dot(min(year, last), number, "your prediction", "bottom left" if year > last / 3 else "bottom right", GUESS, f"your prediction<br>{y} = {show(number)}", symbol="diamond")  # fmt: skip
        return graph

    def _moment(self, y: str, after: int | str | None) -> tuple[int | None, str]:
        """The year of a prediction, and its words. In a model with time, y can be low this year and high at rest."""
        stocks = eq.moves(self._lines)
        if not stocks:
            if after is not None:
                raise ValueError("This model has no time, so a prediction needs no year.")
            return None, ""
        if y.endswith("*"):
            return None, ""
        when_ = self.when if after is None else after
        if when_ is None or when_ == 0:
            return None, f" this {self.time}"
        if isinstance(when_, str):
            if when_ != "rest":
                raise ValueError(f'Write after=20 for 20 {self.time}s, or after="rest" for the resting point.')
            path = Engine(self._lines, self._numbers, self._plan()).path(self._numbers, LONG)
            a, b = path[LONG - 200][y], path[LONG][y]
            if not abs(b - a) <= 1e-4 * max(1, abs(b)):
                raise ValueError(f"{y} does not come to rest in this model. Say a {self.time}, for example after=20.")
            return LONG, " at rest"
        if int(when_) != when_ or not 0 < when_ <= 1000:
            raise ValueError(f"after= needs a number of {self.time}s, such as after=20.")
        when_ = int(when_)
        return when_, f" in {self.time} 1" if when_ == 1 else f" after {when_} {self.time}s"

    def _doubt(self, d: Drawing, y: str, year: int | None) -> object:
        """Words after a prediction when the answer of the model cannot be true."""
        return ""

    def _predicted(self, y: str, guess: float | None, first: object) -> Graph | None:
        """A model can show a prediction in its own main graph."""
        return None

    def _changeable(self) -> tuple[str, ...]:
        return self.inputs

    def _need(self, graph: str, *letters: str) -> None:
        """A student can leave out a line. Then a graph that needs it says so."""
        for i in letters:
            if i not in self._values:
                row = next((r for r in self.rows if r.startswith(i + " =")), i)
                raise ValueError(f"The graph {graph!r} needs one more line in your model, such as  {row}")

    def _own(self, graph: Graph, first: object, x: object, y: object, letter: str, guess: float | None) -> Graph:
        """A prediction inside the main graph of the model."""
        graph._picture.story |= {"first": first, "still": "", "tell": [], "notes": []}
        if guess is not None:
            graph._picture.data.append(diamond(x, y, letter, guess) | {"textposition": "middle left"})
        return graph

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
        country: str | None = None,
        guide: bool = False,
        steps: bool = False,
    ) -> Graph:
        """An interactive graph with a slider for each number of the model. Move them and watch.

        graph: the name of a key graph of the model. Without a name, you get the main one.
        x and y: your own graph, for example plot(x="k", y="y"). x is a number that you can move. y can also be an
            expression such as "s y", or several of them in square brackets. Leave out the name of a graph then.
        sliders: only some of the sliders, for example sliders=["A"], or sliders=[] for a graph without any.
        country: the country with a name in a graph of the world, for example plot("world", country="Bolivia").
        steps: True opens the graph with the button Step by step pressed. One change is told in small steps: which line
            shifts, how the economy moves along the other one, and where the new equilibrium is. Without it, the
            graph opens as usual, and a student can press the button. Graphs without steps refuse it.
        guide: True asks a question first, and then opens four linked graphs one after the other:
            pm.saving().plot("gifts", guide=True).
        """
        if graph is not None and (x is not None or y is not None):
            raise ValueError(f'A graph with a name has its own axes. Write .plot("{graph}"), or your own graph such as .plot(x="k", y="y"), and not both.')  # fmt: skip
        if country is not None:
            if graph not in self.worlds or graph not in self.graphs:
                own = [i for i in self.worlds if i in self.graphs]
                raise ValueError(
                    f"Here, only these graphs name a country: {', '.join(own)}."
                    if len(own) > 1
                    else 'Only a graph of the world names a country, such as pm.money().plot("world", country="Bolivia").'
                )
            made = getattr(self, self.graphs[graph])(country)
        else:
            made = self._plot(graph, x, y)
        if guide:
            if made._picture.guide is None:
                raise ValueError(self.guides.get(graph, self.no_guide))
            made._picture.guided = True
        if steps:
            if not made.has_steps:
                raise ValueError(self.no_steps)
            made._picture.stepped = True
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
            try:
                return self._key_graph(graph)
            except eq.EquationError:  # the student typed only a part of the model, so its graph shows that part
                if graph is not None or not (pair := self._typed_pair()):
                    raise
                return Drawing(self).curve(*pair)
        if (
            x is None
            and y is None
            and not any(b in self._values for _, b in self.axes)
            and (pair := self._typed_pair())
        ):
            return Drawing(self).curve(*pair)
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
        d = self._drawing(x, eq.GREEK.get(y, y) if single else "")
        if single:
            return d.curve(x, eq.GREEK.get(y, y))
        return d.curves(x, [y] if isinstance(y, str) else list(y))

    def _typed_pair(self) -> tuple[str, str] | None:
        """A number and a result that depends on it, for a model that has only some of its usual lines."""
        for x, y in self.axes:
            if x in self._numbers and y in self._values and y not in self._numbers:
                return x, y
        results = [i for i in self._letters() if i not in self._numbers]
        needs = Drawing(self).needs(results[-1]) if results else []
        return (needs[0], results[-1]) if needs else None

    def _key_graph(self, graph: str | None) -> Graph:
        """The named graph, or the main one. After a change, it is the first one that has a slider for it."""
        made = getattr(self, self.graphs[graph or next(iter(self.graphs))])()
        changed = made._scene.moved("any") if graph is None and self._before is not None else []
        if changed and not set(changed) <= {s["letter"] for s in made._picture.sliders if not s.get("extra")}:
            for name in list(self.graphs)[1:]:
                try:
                    other = getattr(self, self.graphs[name])()
                except ValueError:  # this graph needs a line that the student did not type
                    continue
                if set(changed) <= {s["letter"] for s in other._picture.sliders if not s.get("extra")}:
                    return other
        return made

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter, or many years.

        islandia.simulate(k=[1, 8, 27])         three experiments
        islandia.simulate(years=50)             fifty years, for a model with time
        islandia.simulate(years=9, e={1: 2})    a shock: e is 2 in year 1, and then it is over

        A model that counts months, such as pm.jobs(), also takes months: simulate(months=6).
        """
        years = self._how_long(years, values)
        values = self._own_names(values)
        if years is not None:
            return self._simulate_years(whole_number(years, self.time), values)
        if len(values) != 1:
            raise ValueError(
                f"Choose one letter and its values, for example .simulate({self._keyword(self.inputs[0])}=[1, 2, 3])."
            )
        letter, chosen = next(iter(values.items()))
        if letter not in self.inputs and letter not in self._values:
            raise ValueError(f"You can give values to {self._keywords_said()}, and not to {letter!r}.{suggest(letter, [*self.inputs, 'years'])}")
        if isinstance(chosen, (int, float, str, dict)):
            raise ValueError(f"Write the values in square brackets, for example {self._keyword(letter)}=[1, 2, 3].")
        chosen = [float(v) for v in chosen]
        models = [self.change(**{letter: v}) for v in chosen]
        rows = [m._values for m in models]  # the points of the curve below
        letters = [i for i in self._letters() if i != letter and len({row[i] for row in rows}) > 1]
        table = pd.DataFrame({i: [row[i] for row in rows] for i in letters}, index=pd.Index(chosen, name=letter))

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            y = self._column(table, y)
            before = copy.copy(self)
            before._before = None
            made = before._drawing(letter, y).curve(letter, y, values=chosen)
            made._picture.source = f"{made._picture.source} {self._same_tools(y)}".strip()
            return made

        return Result(
            f"{self.place}, with several values of {letter}", table, draw, "", self.meaning, self._usual(table),
            note=self._same_tools(*letters),
        )  # fmt: skip

    def _how_long(self, years: int | None, more: dict) -> int | None:
        """The number of years, or of months in a model that counts months. The word years works in every model."""
        for unit in ("months", "years"):
            if unit in more and unit not in self._values:
                if unit != self.time + "s":
                    raise ValueError(f"This model counts {self.time}s, so write {self.time}s={show(more[unit])}.")
                if years is not None:
                    raise ValueError(f"Write {self.time}s or years, and not both.")
                years = more.pop(unit)
        return years

    def _usual(self, table: pd.DataFrame) -> str | None:
        """The most important column of a table."""
        if self.main in table:
            return self.main
        return next((b for _, b in self.axes if b in table), table.columns[-1] if len(table.columns) else None)

    def _column(self, table: pd.DataFrame, y: str | None) -> str:
        y = eq.GREEK.get(y, y) if y else self._usual(table)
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
                f"for example .simulate({self._keyword(self.inputs[0])}=[1, 2, 3])."
            )
        plan = self._plan()
        for letter, when_and_how in shocks.items():
            if isinstance(when_and_how, (list, tuple)):
                when_and_how = dict(enumerate(when_and_how, start=1))
            if letter not in self.inputs or not isinstance(when_and_how, dict):
                raise ValueError(
                    f"Write a shock with its years, for example {self._keyword(self.inputs[0])}={{1: 2}}. You can use: {self._keywords_said()}."
                )
            plan[letter] = {"years": {str(int(t)): self._number(letter, v) for t, v in when_and_how.items()}, "rest": None if letter in eq.moves(self._lines) else self[letter]}
        stocks = [i for i in eq.moves(self._lines) if not i.startswith("past ")]
        path = Engine(self._lines, self._numbers, plan).path(self._numbers, years)
        main = {y for _, y in self.axes if not y.endswith("*")} | set(self.columns)
        letters = [i for i in self._letters() if i in stocks or i in main or len({clean(v[i]) for v in path}) > 1]
        table = pd.DataFrame(
            {i: [clean(v[i]) for v in path] for i in letters}, index=pd.Index(range(years + 1), name=self.time)
        )

        def draw(y: str | None = None) -> Graph:
            """Draw one letter of the table."""
            return Drawing(self, plan=plan).path(self._column(table, y), years, self.time)

        # a number of year 0 becomes a column for all years
        meaning = {i: m.removesuffix(f" in {self.time} 0") for i, m in self.meaning.items()}
        return Result(f"{self.place}, {years} {self.time}s", table, draw, "", meaning, self._usual(table))

    def compare(self, *others) -> Result:
        """The numbers of several economies, side by side."""
        if not others:
            raise ValueError("Compare with at least one other economy, for example mainland.compare(islandia).")
        for o in others:
            if (
                not isinstance(o, Model)
                or not set(o._letters()) & set(self._letters())
                or type(o).graphs != type(self).graphs
            ):
                raise ValueError(
                    f"{o.name if isinstance(o, Model) else repr(o)} is a different kind of model, so there is nothing to compare."
                )
        models = _apart([self, *others])
        letters = [i for i in self._letters() if all(i in m._letters() for m in models)]
        shown, note = self._shown(models)
        table = pd.DataFrame({m.name: [one[i] for i in letters] for m, one in zip(models, shown)}, index=pd.Index(letters))
        table.insert(0, "meaning", [self.meaning.get(i, "") for i in letters])
        time = "path" in self.graphs and bool(eq.moves(self._lines))
        if len(others) == 1 and time and type(others[0]) is type(self):
            draw = lambda: models[0]._draw_beside(models[1])  # noqa: E731
        else:
            draw = lambda y=None: self._draw_bars(models, y)  # noqa: E731
        return Result(" and ".join(m.name for m in models), table, draw, note=note)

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

    def _draw_bars(self, models: list[Model], y: str | None = None) -> Graph:
        """One result of several economies, as bars. A slider moves all of them in the same way."""
        same = [[eq.text(x) for x in m._lines if not x.is_number] for m in models]
        if any(rows != same[0] or m.inputs != self.inputs for rows, m in zip(same, models, strict=True)):
            raise ValueError("These economies have different equations, so no graph shows all of them. Use .table() to see their numbers.")  # fmt: skip
        me = copy.copy(self)
        me._before, me._two = None, True
        plan = me._plan() if eq.moves(self._lines) else {}
        me._two = False
        # a shock of year 1 stays in year 1, also in the bars for a later year
        d = Drawing(me, plan=None if any("years" in p for p in plan.values()) else plan)
        results = [i for i in self._letters() if i not in self._numbers]
        y = self._column(pd.DataFrame(columns=results), y)
        own = [i for i in self.inputs if len({m[i] for m in models}) > 1]
        late = {"year": self.years} if eq.moves(self._lines) and not y.endswith("*") else {}
        if late and plan:  # a short shock is over in the last year, so the bars show year 1 when only this year is different
            ends = [Engine(m._lines, m._numbers, d.engine.plan).path(m._numbers, self.years) for m in models]
            spread = [max(abs(path[t][y] - ends[0][t][y]) for path in ends) for t in (1, self.years)]
            late = {"year": 1} if spread[1] < 0.05 * spread[0] else late
        now, start = ([d.now(y, at={i: m[i] for i in own}, **late, **more) for m in models] for more in ({}, {"start": True}))  # fmt: skip
        letters = [i for i in d.needs(y) if i not in own]
        d.shift = letters
        names = [m.name for m in models]
        d.frame(names, start, now, width=0.67, cliponaxis=False)
        d.layout["barmode"] = "overlay"
        d.data += [
            {
                "type": "bar",
                "x": names,
                "y": now,
                "width": 0.55,
                "marker": {"color": BLUE},
                "text": labels(now),
                "textposition": "outside",
                "cliponaxis": False,
                "hovertemplate": f"%{{x}}<br>{y} = %{{y:.3~g}}<extra></extra>",
            },
        ]
        d.layout["xaxis"] = axis("", showgrid=False)
        d.layout["yaxis"] = axis(d.axis(y), range=d.range(start, now, 1.3))
        d.layout["margin"] |= {"r": 24}
        what = self.meaning.get(y) or y
        when_ = "" if not late else f" in {self.time} 1" if late["year"] == 1 else f" after {self.years} {self.time}s"
        still = "Move a slider. Which of them changes most?" if letters else "Which one is higher, and why?"
        return d.finish(
            f"{capital(what)}{when_}, side by side", d.story([], letters, still, []), d.sliders(letters)
        )

    def check(self) -> Check:
        """Compare your equations with the model of the library, line by line and with many numbers."""
        if self._fast is None:
            raise ValueError("This is your own model, so the library has nothing to compare it with.")
        fast, rows, graph, good = self._fast(self._numbers), [], None, True
        theirs = {x.name: x for x in fast._lines if x.name}
        others = [fast, *_neighbors(fast, self.inputs)]
        for x in self._lines:
            if x.is_number or not x.name or x.name not in fast._values:
                continue
            here, away = self._agrees(x, others)
            if here and away is None:
                rows.append(
                    f"✓ {x.name} = {show(self._values[x.name])}. Your equation is right, also with other numbers."
                )
                continue
            good = False
            mine_too = "your model" if x.is_open else f"your equation {eq.text(x)}"
            library = eq.text(theirs[x.name]) if x.name in theirs else x.name
            if here:
                other, mine, right = away
                changed = [
                    i
                    for i in fast.inputs
                    if other._values[i] != fast._values[i] and i in (self._numbers if x.is_open else eq.letters_in(x.right))
                ][:2]
                with_ = " and ".join(f"{i} = {show(other._values[i])}" for i in changed) or "other numbers"
                rows += [
                    f"≠ {x.name} = {show(self._values[x.name])} is right here, but only for these numbers.",
                    f"   With {with_}, {mine_too} gives {show(mine)}, and {library} gives {show(right)}.",
                ]
            else:
                rows += [
                    f"≠ {capital(mine_too)} gives {x.name} = {show(self._values[x.name])}.",
                    f"   The library uses {library}, which gives {x.name} = {show(fast._values[x.name])}.",
                ]
            if graph is None:
                graph = self._both(fast, x.name)
        if not good:
            rows.append(
                "Did you want to try something new? Then compare the two curves. If not, look at your equation again."
            )
        return Check("\n".join(rows), good, graph)

    def _agrees(self, x: eq.Line, others: list) -> tuple[bool, tuple | None]:
        """Is this line true in the model of the library, for its numbers of now and for many other numbers?

        Each line gets the numbers of the library, so a mistake in one line does not spoil the next one.
        """
        here, away = True, None
        for n, other in enumerate(others):
            known = self._numbers | other._values
            try:
                if not x.is_open and eq.letters_in(x.right) - set(known):  # a letter that only the student uses
                    mine_too = eq.solve(self._lines, {i: known.get(i, v) for i, v in self._numbers.items()})[0]
                    known = mine_too | known
                if x.is_open:  # P = ? has no equation of its own, so the other lines find it
                    mine = eq.solve(self._lines, {i: other._values.get(i, v) for i, v in self._numbers.items()})[0][
                        x.name
                    ]
                else:
                    mine = eq.calculate(x.right, known)
                right = other._values[x.name]
            except (ValueError, ZeroDivisionError, OverflowError):
                continue
            if abs(mine - right) > 1e-7 * max(1, abs(right)):
                if n == 0:
                    here = False
                away = away or (other, mine, right)
        return here, away

    def _both(self, fast: Model, y: str) -> Graph | None:
        mine, theirs = copy.copy(self), copy.copy(fast)
        rows = [eq.text(x) for x in self._lines if x.is_number]
        try:
            for m, name in ((mine, "your equation"), (theirs, "the library")):
                m._read("\n".join(rows + [_row(x) for x in m._lines if not x.is_number]))
                m.name = m.place = name
                m._before = None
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
            made._picture.data, made._picture.layout = _same_numbers([made._picture.data, made._picture.layout])
            return made
        except (ValueError, KeyError):
            return None

    def __repr__(self) -> str:
        return repr(self.solve())

    def _repr_html_(self) -> str:
        return self.solve()._repr_html_()


def _apart(models: list) -> list:
    """Two economies with the same name get a number: Islandia (1) and Islandia (2)."""
    names, places = [m.name for m in models], [m.place for m in models]
    apart = []
    for k, m in enumerate(models, 1):
        m = copy.copy(m)
        m.name += f" ({k})" if names.count(m.name) > 1 else ""
        m.place += f" ({k})" if places.count(m.place) > 1 else ""
        apart.append(m)
    return apart


def _same_numbers(recipe: object) -> object:
    """The graph of two equations: both use the numbers of now, so that only the equation is different."""
    if isinstance(recipe, list):
        return [_same_numbers(x) for x in recipe]
    if not isinstance(recipe, dict):
        return recipe
    old = recipe.get("start")
    other = {"start": ["equation"]} if recipe.get("$") != "name" and (old is True or "equation" in (old or ())) else {}
    return {k: _same_numbers(v) for k, v in recipe.items()} | other


LONG = 1500  # after so many years, a model that comes to rest is at rest
_UP, _DOWN, _SAME = "goes up", "goes down", "stays the same"
DIRECTIONS = dict.fromkeys(("up", "goes up", "rises", "higher", "more", "↑", _UP), _UP)
DIRECTIONS |= dict.fromkeys(("down", "goes down", "falls", "lower", "less", "↓", _DOWN), _DOWN)
DIRECTIONS |= dict.fromkeys(("same", "the same", "stays", "stays the same", "no change", "equal", _SAME), _SAME)


def _guess(text: str) -> float | str:
    """32, −2, 1/3, or a word such as up."""
    plain = text.replace("−", "-").strip()
    part = re.fullmatch(r"(-?[\d.]+)(?:\s*/\s*([\d.]+))?", plain)
    try:
        return float(part[1]) / float(part[2] or 1) if part else plain
    except (ValueError, ZeroDivisionError):
        return plain


def _verdict(d: Drawing, y: str, guess: float | str, year: int | None, when_: str) -> dict:
    """The answer to a prediction. It follows the sliders too."""
    more = {} if year is None else {"year": year}
    now, start = d.now(y, **more), d.start(y, **more)
    late = words(f" This {d.model.time}, {y} is ", d.now(y), ".") if when_ == " at rest" else ""
    if isinstance(guess, str):
        rise, small = calc("-", now, start), calc("*", calc("+", calc("size", start), 1), 0.0005)
        up, down = calc("-", rise, small), calc("-", calc("*", rise, -1), small)
        test = {_UP: up, _DOWN: down, _SAME: calc("-", small, calc("size", rise))}[guess]
        ends = (" from ", start, " to ", now, f"{when_}.")
        fact = if_positive(up, words(f"{y} goes up", *ends), if_positive(down, words(f"{y} goes down", *ends), if_positive(calc("-", calc("size", rise), 0.005), words(f"{y} hardly changes (", now, ", not ", start, f"){when_}."), words(f"{y} stays at ", now, f"{when_}."))))  # fmt: skip
        return words(
            if_positive(test, "Your prediction is right: ", f"You said that {y} {guess}. In the model, "), fact, late
        )
    near = calc("-", calc("+", calc("*", calc("size", now), 0.02), 0.0005), calc("size", calc("-", now, guess)))
    fact = words(f"{y} = ", now, f"{when_}.")
    return words(if_positive(near, "Your prediction is right: ", f"You predicted {y} = {said(guess)}{when_}. The model finds "), fact, late)  # fmt: skip


def _neighbors(m: Model, letters: tuple[str, ...]) -> list[Model]:
    """The same model with many other numbers, to see whether an equation is right in general."""
    found = []
    for n in range(8):
        new = {}
        for i, letter in enumerate(x for x in m.inputs if x in letters):
            v, factor = m[letter], (0.6, 1.3, 1.7, 0.8, 2.1, 1.45, 0.7)[(3 * n + 2 * i + n * i) % 7]
            new[letter] = clean(v * factor) if v else (0.5, -0.4, 0.9)[(n + i) % 3]
            if letter in m.parts and not abs(new[letter]) < 1:
                new[letter] = v / 2
            if letter in m.whole:
                new[letter] = float(round(new[letter]))
            if letter in m.limits:
                low, high, _ = m.limits[letter]
                new[letter] = min(
                    high if high is not None else new[letter], max(low if low is not None else new[letter], new[letter])
                )
        try:
            found.append(m.change(**new))
        except ValueError:
            continue
    return found


def _row(x: eq.Line) -> str:
    return eq.text(x) + (f"   # {x.meaning}" if x.meaning else "")


class _Free:
    """A prediction may be any number."""

    only_positive = False
    switches: dict[str, tuple] = {}
    parts = ()
    limits: dict[str, tuple] = {}

    def __init__(self, meaning: dict[str, str]):
        self.meaning = meaning


def _only_story(story: dict):
    from pymacro101._live import Picture

    return Picture("", [], {}, story)
