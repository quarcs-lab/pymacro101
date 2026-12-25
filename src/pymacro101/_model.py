"""The commands that every model shares: solve, steps, equations, plot, change, compare, and simulate."""

from __future__ import annotations

import copy
import difflib
from collections.abc import Callable, Iterable

import numpy as np
import pandas as pd

from pymacro101 import _equations as eq
from pymacro101._look import BLUE, dot, figure, line, slider_figure


def clean(value: float) -> float:
    """Take away the dust of computer arithmetic: 400.00000000000006 becomes 400.0."""
    number = float(f"{float(value):.12g}")
    return 0.0 if abs(number) < 1e-14 else number


def show(value: object) -> str:
    """Write a number for a person: 400, 2.67, or 0.167."""
    if isinstance(value, str):
        return value
    number = clean(value)  # type: ignore[arg-type]
    if number != number:
        return ""
    text = f"{number:,.2f}" if abs(number) >= 1 else f"{number:.3g}"
    return text.rstrip("0").rstrip(".") if "." in text and "e" not in text else text


def suggest(word: object, options: Iterable[str]) -> str:
    """A hint for a typing mistake, or an empty text."""
    by_small = {option.lower(): option for option in options}
    close = difflib.get_close_matches(str(word).lower(), by_small, n=1)
    return f" Did you mean {by_small[close[0]]!r}?" if close else ""


def capital(words: str) -> str:
    """Start with a capital letter and keep the rest."""
    return words[:1].upper() + words[1:]


def the(name: str) -> str:
    """Some countries need an article inside a sentence: the United States."""
    needs = (
        "United ",
        "Netherlands",
        "Philippines",
        "Bahamas",
        "Gambia",
        "Maldives",
        "Dominican Republic",
        "Democratic Republic",
        "Central African",
    )
    return f"the {name}" if name.startswith(needs) else name


class Result:
    """What a command gives back: it shows itself as a table, and `.plot()` draws it.

    `.table` is the same table for pandas, with all decimals.
    """

    def __init__(self, title: str, table: pd.DataFrame, draw: Callable | None = None):
        self.title = title
        self.table = table
        self._draw = draw

    def plot(self, *args, **options):
        """Draw the result as an interactive graph."""
        if self._draw is None:
            raise ValueError("This result has no graph. Use .table to see its numbers.")
        return self._draw(*args, **options)

    def _words(self) -> pd.DataFrame:
        words = self.table.map(show)
        words.index = [show(i) for i in words.index]
        return words

    def __repr__(self) -> str:
        return f"{self.title}\n{self._words().to_string()}"

    def _repr_html_(self) -> str:
        return f"<p><b>{self.title}</b></p>{self._words().to_html()}"


class Maths:
    """Equations that a notebook shows as in a book. `print()` shows them as you type them."""

    def __init__(self, rows: list[tuple[str, str, str]]):
        self.rows = rows  # as text, as LaTeX, and the meaning

    def __repr__(self) -> str:
        wide = max(len(words) for words, _, _ in self.rows)
        return "\n".join(f"{words:<{wide}}   # {meaning}" if meaning else words for words, _, meaning in self.rows)

    def _repr_latex_(self) -> str:
        rows = [
            latex.replace("=", "&=", 1) + (rf" && \text{{{meaning}}}" if meaning else "")
            for _, latex, meaning in self.rows
        ]
        return r"$\displaystyle \begin{aligned}" + r" \\[4pt] ".join(rows) + r"\end{aligned}$"


class Code:
    """A Python program as text. It looks the same with and without `print()`."""

    def __init__(self, words: str):
        self.words = words

    def __repr__(self) -> str:
        return self.words


class Model:
    """An economy with some numbers. Each letter of the book is an attribute, such as `islandia.y`."""

    name: str
    inputs: tuple[str, ...] = ()  # the letters that a student can set
    meaning: dict[str, str] = {}  # every letter, in words
    unit = ""  # stands after the name of an axis
    sliders: dict[str, list[float]] = {}  # the values of each slider

    # What each model writes for itself -------------------------------------------------

    def _letters(self) -> list[str]:
        """The letters that `solve` shows."""
        raise NotImplementedError

    def _text(self) -> str:
        """The model as a student would type it for `pm.learn`."""
        raise NotImplementedError

    def _along(self, x: str, values: np.ndarray, y: str) -> np.ndarray:
        """The values of the letter y while the letter x moves and every other number stays."""
        return np.array([self.change(**{x: v})[y] for v in values])

    def _set(self, new: dict[str, float]) -> None:
        for letter, value in new.items():
            setattr(self, letter, value)

    def __getitem__(self, letter: str) -> float:
        """islandia["y"] is the same as islandia.y. It also works for a name such as "past π"."""
        return getattr(self, letter)

    # See the model ---------------------------------------------------------------------

    def solve(self) -> Result:
        """Every number of the model, with its letter and its meaning."""
        letters = self._letters()
        table = pd.DataFrame(
            {"meaning": [self.meaning.get(i, "") for i in letters], "value": [self[i] for i in letters]},
            index=pd.Index(letters),
        )
        return Result(self.name, table, self.plot)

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
        words = {name: show(clean(value)).replace(",", "") for name, value in values.items()}
        rows = []
        for x in (x for group in order for x in group):
            answer = words[x.name] if x.name else ""
            both = []
            for style in ("text", "latex"):
                middle = (
                    eq.write(x.right, style, words)
                    if x.name
                    else f"{eq.write(x.left, style, words)} = {eq.write(x.right, style, words)}"
                )
                both.append(
                    f"{eq.write(x, style)} = {middle} = {answer}" if x.name else f"{eq.write(x, style)}:  {middle}"
                )
            rows.append((both[0], both[1], x.meaning or self.meaning.get(x.name or "", "")))
        for x in lines:
            if x.is_open:
                rows.append(
                    (f"{x.name} = {words[x.name]}", f"{eq.write(x.left, 'latex')} = {words[x.name]}", x.meaning)
                )
        return Maths(rows)

    def python(self, years: int = 50) -> Code:
        """The Python program that does the same calculation, without this library."""
        lines = eq.read(self._text())
        numbers = eq.numbers_of(lines)
        return Code(eq.python(lines, numbers, lambda v: f"{clean(v):.12g}", years))

    # Try something ---------------------------------------------------------------------

    def change(self, name: str | None = None, **new: float):
        """A copy of the economy with other numbers. The first economy stays as it is."""
        if not new and name is None:
            raise ValueError(f"Say what changes, for example .change({self.inputs[0]}=3).")
        for letter in new:
            if letter not in self.inputs:
                raise ValueError(
                    f"This model has no number {letter!r} to change. You can change: {', '.join(self.inputs)}."
                )
        other = copy.copy(self)
        other._set({letter: self._number(letter, value) for letter, value in new.items()})
        other.name = name or f"{self.name}, " + ", ".join(f"{i} = {show(v)}" for i, v in new.items())
        return other

    def simulate(self, years: int | None = None, **values) -> Result:
        """Many values of one letter: islandia.simulate(k=[1, 8, 27])."""
        if years is not None:
            return self._simulate_years(years, values)
        if len(values) != 1:
            raise ValueError(f"Choose one letter and its values, for example .simulate({self.inputs[0]}=[1, 2, 3]).")
        letter, chosen = next(iter(values.items()))
        if isinstance(chosen, (int, float, str, dict)):
            raise ValueError(f"Write the values in square brackets, for example {letter}=[1, 2, 3].")
        return self._path(
            [self.change(**{letter: v}) for v in chosen], letter, f"{self.name}, with several values of {letter}"
        )

    def _next_year(self):
        """The same economy one year later. Only models with time have it."""
        raise ValueError(
            f"This model has no time. Use the values of one letter, for example .simulate({self.inputs[0]}=[1, 2, 3])."
        )

    def _simulate_years(self, years: int, shocks: dict[str, dict[int, float]]) -> Result:
        """Year 0 is the economy as it is. A shock such as e={1: 2} lasts only in the years that it names."""
        for letter, plan in shocks.items():
            if letter not in self.inputs or not isinstance(plan, dict):
                raise ValueError(
                    f"Write a shock with its years, for example {self.inputs[-1]}={{1: 2}}. You can use: {', '.join(self.inputs)}."
                )
        now, models, usual = self, [self], {letter: self[letter] for letter in shocks}
        for year in range(1, int(years) + 1):
            now = now._next_year()
            if shocks:
                now = now.change(
                    name=self.name, **{letter: plan.get(year, usual[letter]) for letter, plan in shocks.items()}
                )
            models.append(now)
        return self._path(models, "year", f"{self.name}, {years} years", list(range(int(years) + 1)))

    def _path(self, models: list, along: str, title: str, index: list[float] | None = None) -> Result:
        letters = [i for i in self._letters() if i != along and len({m[i] for m in models}) > 1]
        table = pd.DataFrame(
            {i: [m[i] for m in models] for i in letters},
            index=pd.Index(index or [m[along] for m in models], name=along),
        )

        def draw(y: str | None = None):
            """Draw one letter of the table."""
            y = eq.GREEK.get(y, y) if y else ("y" if "y" in table else table.columns[-1])
            if y not in table:
                raise ValueError(f"The table has no {y!r}. You can draw: {', '.join(table.columns)}.")
            fig = figure(
                f"{capital(self.meaning.get(y, '') or y)} in {the(self.name)}",
                "",
                "Year" if along == "year" else self._axis(along),
                self._axis(y),
            )
            line(fig, table.index, table[y], BLUE, hover=f"{along} = %{{x:.3~g}}<br>{y} = %{{y:.3~g}}", points=True)
            fig.update_yaxes(range=[min(0, 1.12 * table[y].min()), 1.12 * max(0, table[y].max())])
            return fig

        return Result(title, table, draw)

    def compare(self, *others) -> Result:
        """The numbers of several economies, side by side."""
        models = [self, *others]
        letters = [i for i in self._letters() if all(i in m._letters() for m in models)]
        table = pd.DataFrame({m.name: [m[i] for i in letters] for m in models}, index=pd.Index(letters))
        table.insert(0, "meaning", [self.meaning.get(i, "") for i in letters])
        return Result(" and ".join(m.name for m in models), table)

    # Small helpers ---------------------------------------------------------------------

    def _axis(self, letter: str) -> str:
        words = self.meaning.get(letter)
        return (f"{capital(words)}, {letter}" if words else letter) + self.unit

    def _draw_curve(self, x: str, y: str, to: float | None = None):
        """The graph of one letter against another one, with a dot for this economy.

        The learning group and the simulation group both use this graph, so they draw the same picture.
        """
        here, there = self[x], self[y]
        to = to or max(2.5 * here, 30)
        # equal steps of the cube root give a smooth curve near zero, where it can be steep
        values = np.linspace(np.cbrt(to) / 200, np.cbrt(to), 200) ** 3
        curve = self._along(x, values, y)
        equation = next(x for x in eq.read(self._text()) if x.name == y)
        fig = figure(
            f"{capital(self.meaning.get(y, '') or y)} in {the(self.name)}",
            eq.write(equation, "html"),
            self._axis(x),
            self._axis(y),
            xaxis_range=[0, to],
            yaxis_range=[min(0, 1.12 * curve.min()), 1.12 * max(curve.max(), there)],
        )
        line(fig, values, curve, BLUE, self.name, f"<b>{self.name}</b><br>{x} = %{{x:.3~g}}<br>{y} = %{{y:.3~g}}")
        dot(
            fig,
            here,
            there,
            f"{y} = {show(there)}",
            hover=f"<b>{self.name}</b><br>{x} = {show(here)}<br>{y} = {show(there)}",
        )
        return fig

    def _with_slider(self, draw: Callable, slider: str | dict[str, list[float]]):
        """Repeat a graph for many values of one letter, and join the pictures with a slider."""
        letter, values = next(iter(slider.items())) if isinstance(slider, dict) else (slider, None)
        if letter not in self.inputs:
            raise ValueError(f"There is no slider for {letter!r}. You can move: {', '.join(self.inputs)}.")
        start = self[letter]
        values = sorted({*(values or self.sliders.get(letter) or [clean(start * i / 4) for i in range(1, 9)]), start})
        models = [self.change(name=self.name, **{letter: v}) for v in values]
        return slider_figure(draw, models, letter, [show(v) for v in values], values.index(start))

    def _number(self, letter: str, value: object) -> float:
        """Accept only a positive number, and explain the problem in plain words."""
        words = f"{letter} ({self.meaning[letter]})" if self.meaning.get(letter) else letter
        try:
            number = float(value)  # type: ignore[arg-type]
        except (TypeError, ValueError):
            raise ValueError(f"{words} has to be a number, not {value!r}.") from None
        if not 0 < number < float("inf"):
            raise ValueError(f"{words} has to be larger than zero, not {show(number)}.")
        return clean(number)

    def __repr__(self) -> str:
        return repr(self.solve())

    def _repr_html_(self) -> str:
        return self.solve()._repr_html_()
